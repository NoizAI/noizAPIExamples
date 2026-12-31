"""Noiz TTS plugin for LiveKit Agents (v1.x).

Uses Noiz's Text-to-Speech REST API (`POST https://noiz.ai/v1/text-to-speech`)
with optional real-time chunked WAV streaming (`stream=true`), emotion control,
and custom cloned voices.

Environment variable:
    NOIZ_API_KEY: Raw Noiz API key from https://developers.noiz.ai/api-keys
"""

from __future__ import annotations

import asyncio
import json
import os
from dataclasses import dataclass, field, replace
from typing import Any

import aiohttp
from livekit.agents import (
    APIConnectionError,
    APIConnectOptions,
    APIStatusError,
    APITimeoutError,
    tts,
    utils,
)
from livekit.agents.types import DEFAULT_API_CONNECT_OPTIONS

DEFAULT_BASE_URL = "https://noiz.ai/v1"
DEFAULT_SAMPLE_RATE = 24000
V3_SAMPLE_RATE = 48000
NUM_CHANNELS = 1


@dataclass
class _NoizTTSOptions:
    api_key: str = field(repr=False)
    base_url: str
    voice_id: str | None
    model_id: str | None
    output_format: str
    speed: float
    target_lang: str | None
    quality_preset: int
    similarity_enh: bool
    emo: dict[str, float] | None
    trim_silence: bool
    stream: bool


class NoizTTS(tts.TTS):
    """LiveKit Agents TTS adapter backed by the Noiz Voice AI API.

    Example:
        ```python
        from livekit.agents import AgentSession
        from noiz_tts import NoizTTS

        session = AgentSession(
            tts=NoizTTS(
                voice_id="your_voice_id",
                stream=True,
                emo={"Joy": 0.6},
            ),
            # stt=..., llm=..., vad=...
        )
        ```
    """

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str = DEFAULT_BASE_URL,
        voice_id: str | None = None,
        model_id: str | None = None,
        output_format: str = "wav",
        speed: float = 1.0,
        target_lang: str | None = None,
        quality_preset: int = 3,
        similarity_enh: bool = False,
        emo: dict[str, float] | None = None,
        trim_silence: bool = False,
        stream: bool = True,
        sample_rate: int | None = None,
        http_session: aiohttp.ClientSession | None = None,
    ) -> None:
        resolved_key = api_key or os.environ.get("NOIZ_API_KEY", "").strip()
        if not resolved_key:
            raise ValueError(
                "NOIZ_API_KEY must be set via environment variable or api_key argument. "
                "Create one at https://developers.noiz.ai/api-keys"
            )

        if output_format not in ("wav", "mp3"):
            raise ValueError("output_format must be 'wav' or 'mp3'")
        if model_id is not None and model_id not in ("v1", "v2", "v3"):
            raise ValueError("model_id must be one of 'v1', 'v2', 'v3'")

        resolved_sample_rate = sample_rate or (
            V3_SAMPLE_RATE if model_id == "v3" else DEFAULT_SAMPLE_RATE
        )
        super().__init__(
            capabilities=tts.TTSCapabilities(streaming=False),
            sample_rate=resolved_sample_rate,
            num_channels=NUM_CHANNELS,
        )

        self._opts = _NoizTTSOptions(
            api_key=resolved_key,
            base_url=base_url.rstrip("/"),
            voice_id=voice_id,
            model_id=model_id,
            output_format="wav" if stream else output_format,
            speed=speed,
            target_lang=target_lang,
            quality_preset=quality_preset,
            similarity_enh=similarity_enh,
            emo=dict(emo) if emo else None,
            trim_silence=trim_silence,
            stream=stream,
        )
        self._session = http_session
        self._owns_session = http_session is None

    def _ensure_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
            self._owns_session = True
        return self._session

    def update_options(
        self,
        *,
        voice_id: str | None = None,
        model_id: str | None = None,
        speed: float | None = None,
        target_lang: str | None = None,
        emo: dict[str, float] | None = None,
        trim_silence: bool | None = None,
        stream: bool | None = None,
    ) -> None:
        """Update synthesis options for subsequent turns."""
        updates: dict[str, Any] = {}
        if voice_id is not None:
            updates["voice_id"] = voice_id
        if model_id is not None:
            if model_id not in ("v1", "v2", "v3"):
                raise ValueError("model_id must be one of 'v1', 'v2', 'v3'")
            updates["model_id"] = model_id
        if speed is not None:
            updates["speed"] = speed
        if target_lang is not None:
            updates["target_lang"] = target_lang
        if emo is not None:
            updates["emo"] = dict(emo)
        if trim_silence is not None:
            updates["trim_silence"] = trim_silence
        if stream is not None:
            updates["stream"] = stream
            if stream:
                updates["output_format"] = "wav"
        if updates:
            self._opts = replace(self._opts, **updates)

    def synthesize(
        self,
        text: str,
        *,
        conn_options: APIConnectOptions = DEFAULT_API_CONNECT_OPTIONS,
    ) -> tts.ChunkedStream:
        return _NoizChunkedStream(
            tts_instance=self,
            input_text=text,
            conn_options=conn_options,
        )

    async def aclose(self) -> None:
        if self._owns_session and self._session is not None and not self._session.closed:
            await self._session.close()
        await super().aclose()


def _build_form_data(text: str, opts: _NoizTTSOptions) -> aiohttp.FormData:
    form = aiohttp.FormData()
    form.add_field("text", text)
    form.add_field("output_format", "wav" if opts.stream else opts.output_format)
    form.add_field("speed", str(opts.speed))
    form.add_field("quality_preset", str(opts.quality_preset))
    form.add_field("similarity_enh", "true" if opts.similarity_enh else "false")
    form.add_field("trim_silence", "true" if opts.trim_silence else "false")
    form.add_field("stream", "true" if opts.stream else "false")
    if opts.voice_id:
        form.add_field("voice_id", opts.voice_id)
    if opts.model_id:
        form.add_field("model_id", opts.model_id)
    if opts.target_lang:
        form.add_field("target_lang", opts.target_lang)
    if opts.emo:
        form.add_field("emo", json.dumps(opts.emo, separators=(",", ":")))
    return form


class _NoizChunkedStream(tts.ChunkedStream):
    def __init__(
        self,
        *,
        tts_instance: NoizTTS,
        input_text: str,
        conn_options: APIConnectOptions,
    ) -> None:
        self._noiz_tts = tts_instance
        self._opts = replace(tts_instance._opts)
        super().__init__(tts=tts_instance, input_text=input_text, conn_options=conn_options)

    async def _run(self, output_emitter: tts.AudioEmitter) -> None:
        request_id = utils.shortuuid()
        mime_type = "audio/wav" if (self._opts.stream or self._opts.output_format == "wav") else "audio/mp3"
        url = f"{self._opts.base_url}/text-to-speech"
        headers = {
            # Noiz expects the raw API key in Authorization (no "Bearer " prefix).
            "Authorization": self._opts.api_key,
        }
        form = _build_form_data(self._input_text, self._opts)
        timeout = aiohttp.ClientTimeout(
            total=None,
            sock_connect=self._conn_options.timeout,
            sock_read=max(self._conn_options.timeout, 30.0),
        )

        session = self._noiz_tts._ensure_session()
        try:
            async with session.post(url, headers=headers, data=form, timeout=timeout) as resp:
                if resp.status != 200:
                    body = await resp.text()
                    raise APIStatusError(
                        message=f"Noiz TTS request failed ({resp.status})",
                        status_code=resp.status,
                        request_id=request_id,
                        body=body[:500],
                    )

                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type.lower():
                    body = await resp.text()
                    raise APIStatusError(
                        message="Noiz TTS returned JSON error payload instead of audio",
                        status_code=resp.status,
                        request_id=request_id,
                        body=body[:500],
                    )

                output_emitter.initialize(
                    request_id=request_id,
                    sample_rate=self._noiz_tts.sample_rate,
                    num_channels=self._noiz_tts.num_channels,
                    mime_type=mime_type,
                )

                async for chunk in resp.content.iter_chunked(8192):
                    if chunk:
                        output_emitter.push(chunk)

                output_emitter.flush()
        except asyncio.TimeoutError as exc:
            raise APITimeoutError(retryable=True) from exc
        except aiohttp.ClientError as exc:
            raise APIConnectionError(retryable=True) from exc

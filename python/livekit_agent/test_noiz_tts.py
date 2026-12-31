"""Offline pure-mock unit tests for NoizTTS (LiveKit Agents plugin).

Runs with `python -m unittest test_noiz_tts.py -v` without hitting live APIs
or requiring livekit-agents to be installed in the test environment.
"""

from __future__ import annotations

import asyncio
import importlib
import json
import os
import sys
import types
import unittest
from dataclasses import dataclass
from typing import Any
from unittest.mock import patch

import aiohttp


def _install_livekit_stub_if_missing() -> None:
    if "livekit.agents" in sys.modules:
        return
    try:
        import livekit.agents  # noqa: F401
        return
    except ImportError:
        pass

    livekit_mod = types.ModuleType("livekit")
    agents_mod = types.ModuleType("livekit.agents")
    tts_mod = types.ModuleType("livekit.agents.tts")
    types_mod = types.ModuleType("livekit.agents.types")
    utils_mod = types.ModuleType("livekit.agents.utils")

    class APIConnectionError(Exception):
        def __init__(self, message: str = "connection error", *, retryable: bool = True):
            super().__init__(message)
            self.retryable = retryable

    class APITimeoutError(APIConnectionError):
        pass

    class APIStatusError(Exception):
        def __init__(
            self,
            message: str,
            *,
            status_code: int,
            request_id: str | None = None,
            body: Any = None,
        ):
            super().__init__(message)
            self.status_code = status_code
            self.request_id = request_id
            self.body = body

    @dataclass(frozen=True)
    class APIConnectOptions:
        max_retry: int = 3
        retry_interval: float = 2.0
        timeout: float = 10.0

    DEFAULT_API_CONNECT_OPTIONS = APIConnectOptions()

    @dataclass(frozen=True)
    class TTSCapabilities:
        streaming: bool = False

    class TTS:
        def __init__(
            self,
            *,
            capabilities: TTSCapabilities,
            sample_rate: int,
            num_channels: int,
        ):
            self.capabilities = capabilities
            self.sample_rate = sample_rate
            self.num_channels = num_channels

        async def aclose(self) -> None:
            return None

    class ChunkedStream:
        def __init__(self, *, tts: TTS, input_text: str, conn_options: APIConnectOptions):
            self._tts = tts
            self._input_text = input_text
            self._conn_options = conn_options

    class AudioEmitter:
        pass

    tts_mod.TTS = TTS
    tts_mod.TTSCapabilities = TTSCapabilities
    tts_mod.ChunkedStream = ChunkedStream
    tts_mod.AudioEmitter = AudioEmitter

    types_mod.APIConnectOptions = APIConnectOptions
    types_mod.DEFAULT_API_CONNECT_OPTIONS = DEFAULT_API_CONNECT_OPTIONS

    utils_mod.shortuuid = lambda: "req_test_1234"

    agents_mod.APIConnectionError = APIConnectionError
    agents_mod.APITimeoutError = APITimeoutError
    agents_mod.APIStatusError = APIStatusError
    agents_mod.APIConnectOptions = APIConnectOptions
    agents_mod.tts = tts_mod
    agents_mod.types = types_mod
    agents_mod.utils = utils_mod

    livekit_mod.agents = agents_mod
    sys.modules["livekit"] = livekit_mod
    sys.modules["livekit.agents"] = agents_mod
    sys.modules["livekit.agents.tts"] = tts_mod
    sys.modules["livekit.agents.types"] = types_mod
    sys.modules["livekit.agents.utils"] = utils_mod


_install_livekit_stub_if_missing()
noiz_tts = importlib.import_module("noiz_tts")
from livekit.agents import APIConnectionError, APIStatusError, APITimeoutError  # noqa: E402


class _FakeEmitter:
    def __init__(self) -> None:
        self.init_kwargs: dict[str, Any] | None = None
        self.chunks: list[bytes] = []
        self.flushed = False

    def initialize(self, **kwargs: Any) -> None:
        self.init_kwargs = kwargs

    def push(self, chunk: bytes) -> None:
        self.chunks.append(chunk)

    def flush(self) -> None:
        self.flushed = True


class _FakeStreamContent:
    def __init__(self, chunks: list[bytes]) -> None:
        self._chunks = chunks

    async def iter_chunked(self, _n: int):
        for chunk in self._chunks:
            yield chunk


class _FakeResponse:
    def __init__(
        self,
        *,
        status: int = 200,
        headers: dict[str, str] | None = None,
        chunks: list[bytes] | None = None,
        text_body: str = "",
    ) -> None:
        self.status = status
        self.headers = headers or {"Content-Type": "audio/wav"}
        self.content = _FakeStreamContent(chunks or [])
        self._text_body = text_body

    async def text(self) -> str:
        return self._text_body

    async def __aenter__(self) -> _FakeResponse:
        return self

    async def __aexit__(self, exc_type, exc, tb) -> bool:
        return False


class _FakeSession:
    def __init__(self, response: _FakeResponse | Exception) -> None:
        self.response = response
        self.closed = False
        self.calls: list[dict[str, Any]] = []

    def post(self, url: str, *, headers: dict[str, str], data: aiohttp.FormData, timeout: Any):
        self.calls.append({"url": url, "headers": headers, "data": data, "timeout": timeout})
        if isinstance(self.response, Exception):
            raise self.response
        return self.response

    async def close(self) -> None:
        self.closed = True


def _extract_form_fields(form: aiohttp.FormData) -> dict[str, str]:
    fields: dict[str, str] = {}
    for type_options, _headers, value in form._fields:
        fields[type_options["name"]] = value
    return fields


class TestNoizTTS(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        # The real SDK launches background synthesis in __init__. These tests
        # drive _run explicitly, so prevent a second request and task leaks.
        def init(stream, *, tts, input_text, conn_options):
            stream._tts = tts
            stream._input_text = input_text
            stream._conn_options = conn_options

        patcher = patch.object(noiz_tts.tts.ChunkedStream, "__init__", init)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_requires_api_key(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                noiz_tts.NoizTTS()

    def test_env_key_and_v3_sample_rate(self) -> None:
        with patch.dict(os.environ, {"NOIZ_API_KEY": "test_raw_key"}, clear=True):
            tts = noiz_tts.NoizTTS(model_id="v3")
            self.assertEqual(tts.sample_rate, 48000)
            self.assertEqual(tts.num_channels, 1)

    async def test_stream_wav_happy_path_uses_raw_auth_header(self) -> None:
        resp = _FakeResponse(
            status=200,
            headers={"Content-Type": "audio/wav"},
            chunks=[b"RIFF\x00\x00", b"\x01\x02\x03\x04"],
        )
        session = _FakeSession(resp)
        tts = noiz_tts.NoizTTS(
            api_key="raw_key_abc",
            voice_id="voice_123",
            stream=True,
            speed=1.1,
            target_lang="en",
            emo={"Joy": 0.7},
            http_session=session,
        )
        emitter = _FakeEmitter()
        stream = tts.synthesize("Hello from LiveKit")
        await stream._run(emitter)

        self.assertEqual(len(session.calls), 1)
        call = session.calls[0]
        self.assertEqual(call["url"], "https://noiz.ai/v1/text-to-speech")
        self.assertEqual(call["headers"]["Authorization"], "raw_key_abc")
        self.assertFalse(call["headers"]["Authorization"].startswith("Bearer "))

        fields = _extract_form_fields(call["data"])
        self.assertEqual(fields["text"], "Hello from LiveKit")
        self.assertEqual(fields["voice_id"], "voice_123")
        self.assertEqual(fields["stream"], "true")
        self.assertEqual(fields["output_format"], "wav")
        self.assertEqual(fields["speed"], "1.1")
        self.assertEqual(fields["target_lang"], "en")
        self.assertEqual(json.loads(fields["emo"]), {"Joy": 0.7})

        self.assertIsNotNone(emitter.init_kwargs)
        self.assertEqual(emitter.init_kwargs["mime_type"], "audio/wav")
        self.assertEqual(emitter.init_kwargs["sample_rate"], 24000)
        self.assertEqual(b"".join(emitter.chunks), b"RIFF\x00\x00\x01\x02\x03\x04")
        self.assertTrue(emitter.flushed)

    async def test_buffered_mp3_and_update_options(self) -> None:
        resp = _FakeResponse(
            status=200,
            headers={"Content-Type": "audio/mpeg"},
            chunks=[b"ID3mp3bytes"],
        )
        session = _FakeSession(resp)
        tts = noiz_tts.NoizTTS(
            api_key="raw_key_abc",
            stream=False,
            output_format="mp3",
            http_session=session,
        )
        tts.update_options(voice_id="voice_updated", speed=0.9)

        emitter = _FakeEmitter()
        await tts.synthesize("Buffered MP3")._run(emitter)

        fields = _extract_form_fields(session.calls[0]["data"])
        self.assertEqual(fields["stream"], "false")
        self.assertEqual(fields["output_format"], "mp3")
        self.assertEqual(fields["voice_id"], "voice_updated")
        self.assertEqual(fields["speed"], "0.9")
        self.assertEqual(emitter.init_kwargs["mime_type"], "audio/mp3")

    async def test_http_402_raises_api_status_error(self) -> None:
        resp = _FakeResponse(
            status=402,
            headers={"Content-Type": "application/json"},
            text_body='{"code":402,"message":"Insufficient credits"}',
        )
        session = _FakeSession(resp)
        tts = noiz_tts.NoizTTS(api_key="raw_key_abc", http_session=session)
        with self.assertRaises(APIStatusError) as ctx:
            await tts.synthesize("No credits")._run(_FakeEmitter())
        self.assertEqual(ctx.exception.status_code, 402)

    async def test_json_error_with_200_status_rejected(self) -> None:
        resp = _FakeResponse(
            status=200,
            headers={"Content-Type": "application/json; charset=utf-8"},
            text_body='{"code":400,"message":"invalid voice_id"}',
        )
        session = _FakeSession(resp)
        tts = noiz_tts.NoizTTS(api_key="raw_key_abc", http_session=session)
        with self.assertRaises(APIStatusError):
            await tts.synthesize("Bad voice")._run(_FakeEmitter())

    async def test_timeout_and_client_error_mapped(self) -> None:
        timeout_tts = noiz_tts.NoizTTS(
            api_key="raw_key_abc",
            http_session=_FakeSession(asyncio.TimeoutError()),
        )
        with self.assertRaises(APITimeoutError):
            await timeout_tts.synthesize("Timeout")._run(_FakeEmitter())

        conn_tts = noiz_tts.NoizTTS(
            api_key="raw_key_abc",
            http_session=_FakeSession(aiohttp.ClientConnectionError("reset")),
        )
        with self.assertRaises(APIConnectionError):
            await conn_tts.synthesize("Network reset")._run(_FakeEmitter())


if __name__ == "__main__":
    unittest.main()

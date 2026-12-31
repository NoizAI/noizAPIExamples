"""Minimal LiveKit Agents voice assistant using Noiz TTS.

Prerequisites:
    pip install -r requirements.txt
    export NOIZ_API_KEY="your_noiz_api_key"
    export OPENAI_API_KEY="your_openai_api_key"
    export LIVEKIT_URL="wss://your-project.livekit.cloud"
    export LIVEKIT_API_KEY="your_livekit_key"
    export LIVEKIT_API_SECRET="your_livekit_secret"

Run:
    python agent.py dev
"""

from __future__ import annotations

import os

from livekit import agents
from livekit.agents import Agent, AgentSession
from livekit.plugins import openai, silero

from noiz_tts import NoizTTS


class NoizVoiceAssistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=(
                "You are a concise, friendly real-time voice assistant. "
                "Keep replies under two short sentences so speech stays snappy."
            )
        )


async def entrypoint(ctx: agents.JobContext) -> None:
    session = AgentSession(
        vad=silero.VAD.load(),
        stt=openai.STT(),
        llm=openai.LLM(model="gpt-4o-mini"),
        tts=NoizTTS(
            voice_id=os.environ.get("NOIZ_VOICE_ID") or None,
            stream=True,
            speed=1.0,
        ),
    )

    await session.start(room=ctx.room, agent=NoizVoiceAssistant())
    await session.generate_reply(
        instructions="Greet the caller warmly in one short sentence."
    )


if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))

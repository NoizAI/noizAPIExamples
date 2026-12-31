# LiveKit Agents + Noiz TTS

Drop-in [LiveKit Agents](https://github.com/livekit/agents) (Python v1.x) TTS plugin powered by the [Noiz Voice AI API](https://developers.noiz.ai/) — with low-latency chunked WAV streaming, custom cloned voices, and emotion control.

- **Free tier**: 10,000 free characters included on every new account (no credit card required).
- **Get an API key**: [developers.noiz.ai/api-keys](https://developers.noiz.ai/api-keys)
- **Pricing & voice cloning guide**: [developers.noiz.ai/guides/tts-pricing](https://developers.noiz.ai/guides/tts-pricing)

## Install

```bash
cd python/livekit_agent  # from the repository root
python -m pip install -r requirements.txt
```

## Configure

```bash
export NOIZ_API_KEY="your_noiz_api_key"
# Optional: use any custom cloned voice ID from POST /v1/voices
# export NOIZ_VOICE_ID="your_voice_id"

# LiveKit + STT/LLM credentials for the full voice agent demo
export OPENAI_API_KEY="your_openai_api_key"
export LIVEKIT_URL="wss://your-project.livekit.cloud"
export LIVEKIT_API_KEY="your_livekit_key"
export LIVEKIT_API_SECRET="your_livekit_secret"
```

## Run the Voice Agent

```bash
python agent.py download-files
python agent.py dev
```

## Standalone Plugin Usage

```python
from livekit.agents import AgentSession
from noiz_tts import NoizTTS

tts = NoizTTS(
    # Reads NOIZ_API_KEY from environment automatically
    # voice_id="your_voice_id",
    stream=True,             # Low-latency chunked WAV stream
    speed=1.0,
    emo={"Joy": 0.6},        # Optional expressive emotion weights
)

session = AgentSession(tts=tts)
```

## Notes

- Noiz expects the raw API key in the `Authorization` header (without a `Bearer ` prefix); `NoizTTS` handles this automatically.
- `stream=True` uses `POST /v1/text-to-speech` with `stream=true` (chunked WAV audio). LiveKit submits complete text segments. The plugin streams audio back for each segment. Set `stream=False, output_format="mp3"` if you prefer buffered MP3 responses.
- Need a voice MCP server for Claude Code, Cursor, or Codex instead? See [developers.noiz.ai/guides/voice-mcp](https://developers.noiz.ai/guides/voice-mcp).

## Run Unit Tests (Offline / Mocked)

```bash
python -m unittest test_noiz_tts.py -v
```

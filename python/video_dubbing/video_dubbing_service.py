"""
Noiz.ai TTS API - Video Dubbing Service

Use Case: Video dubbing platforms that need to replace or add voiceovers
in multiple languages while maintaining lip-sync timing.

Features demonstrated:
  - Duration-controlled TTS to match original speech segments
  - Multi-language dubbing with the same cloned voice
  - Batch processing of subtitle segments
  - MP3 output for web delivery
"""

import os
import json
import time
import requests

BASE_URL = "https://noiz.ai/v1"
API_KEY = os.environ.get("NOIZ_API_KEY", "YOUR_API_KEY")
HEADERS = {"Authorization": API_KEY}


def tts_segment(
    text: str,
    voice_id: str,
    duration: float,
    target_lang: str,
    output_format: str = "wav",
) -> bytes | None:
    """Generate a single dubbed audio segment with duration control."""
    resp = requests.post(
        f"{BASE_URL}/text-to-speech",
        headers=HEADERS,
        data={
            "text": text,
            "voice_id": voice_id,
            "duration": duration,
            "target_lang": target_lang,
            "output_format": output_format,
            "trim_silence": True,
        },
    )
    if resp.status_code == 200:
        return resp.content
    print(f"  TTS error: {resp.status_code} - {resp.text}")
    return None


def clone_speaker_voice(audio_url: str, speaker_name: str, language: str) -> str | None:
    """Clone the original speaker's voice for dubbing."""
    resp = requests.post(
        f"{BASE_URL}/voices",
        headers=HEADERS,
        data={
            "voice_url": audio_url,
            "display_name": f"dub_{speaker_name}",
            "language": language,
            "denoise": "true",
        },
    )
    if resp.status_code == 200:
        result = resp.json()
        if result.get("code") == 0:
            return result["data"]["voice_id"]
    return None


def dub_video(subtitle_segments: list, voice_id: str, target_lang: str, output_dir: str):
    """
    Dub an entire video from subtitle segments.

    Each segment: {"start": 1.5, "end": 4.2, "text": "translated text"}
    """
    os.makedirs(output_dir, exist_ok=True)

    for i, seg in enumerate(subtitle_segments):
        duration = seg["end"] - seg["start"]
        print(f"  Segment {i+1}/{len(subtitle_segments)}: "
              f"[{seg['start']:.1f}s - {seg['end']:.1f}s] {seg['text'][:40]}...")

        audio = tts_segment(
            text=seg["text"],
            voice_id=voice_id,
            duration=duration,
            target_lang=target_lang,
        )
        if audio:
            path = os.path.join(output_dir, f"segment_{i:04d}.wav")
            with open(path, "wb") as f:
                f.write(audio)

        time.sleep(0.3)

    print(f"\nAll segments saved to {output_dir}/")


# ---------------------------------------------------------------------------
# Example: Dub a product video (localized narration)
# ---------------------------------------------------------------------------
def example_video_dubbing():
    print("=== Video dubbing: product overview ===\n")

    # Step 1: Clone the original speaker's voice
    print("[Step 1] Cloning original speaker voice...")
    voice_id = clone_speaker_voice(
        audio_url="https://example.com/original_speaker.wav",
        speaker_name="narrator",
        language="en",
    )
    if not voice_id:
        print("Using fallback voice ID")
        voice_id = "YOUR_VOICE_ID"

    # Step 2: Prepare translated subtitle segments (typically from SRT/ASS files)
    subtitle_segments = [
        {"start": 0.0, "end": 3.5, "text": "Welcome to our product overview video."},
        {"start": 3.8, "end": 7.2, "text": "Today we will walk through three core capabilities."},
        {"start": 7.5, "end": 12.0, "text": "First, real-time speech synthesis with sub-three-hundred-millisecond latency."},
        {"start": 12.3, "end": 16.8, "text": "Second, voice cloning from a short sample to match any speaker style."},
        {"start": 17.0, "end": 21.5, "text": "Third, expressive emotion control for natural, lifelike delivery."},
    ]

    # Step 3: Generate dubbed audio for each segment
    print("\n[Step 2] Generating dubbed segments...")
    dub_video(subtitle_segments, voice_id, target_lang="en", output_dir="dubbed_output")


# ---------------------------------------------------------------------------
# Example: Multi-language dubbing from the same source
# ---------------------------------------------------------------------------
def example_multi_language():
    print("\n=== Multi-Language Dubbing ===\n")

    voice_id = "YOUR_VOICE_ID"
    original_text = "Welcome to our platform. We provide the best voice synthesis technology."

    translations = {
        "en": "Welcome to our platform. We provide best-in-class speech synthesis.",
        "es": "Bienvenido a nuestra plataforma. Ofrecemos sintesis de voz de clase mundial.",
    }

    for lang, text in translations.items():
        print(f"  Generating {lang.upper()} version...")
        audio = tts_segment(text, voice_id, duration=5.0, target_lang=lang, output_format="mp3")
        if audio:
            path = f"dubbed_{lang}.mp3"
            with open(path, "wb") as f:
                f.write(audio)
            print(f"    Saved: {path}")
        time.sleep(0.5)


if __name__ == "__main__":
    example_video_dubbing()
    example_multi_language()

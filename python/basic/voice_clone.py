"""
Noiz.ai TTS API - Voice Cloning Example

Demonstrates:
  - Clone a voice from a local audio file
  - Clone a voice from a remote URL
  - Clone with noise reduction
  - Use the cloned voice for TTS
"""

import os
import requests

BASE_URL = "https://noiz.ai/v1"
API_KEY = os.environ.get("NOIZ_API_KEY", "YOUR_API_KEY")

HEADERS = {
    "Authorization": API_KEY,
}


def clone_voice_from_file(
    file_path: str,
    display_name: str,
    language: str = "en",
    denoise: bool = False,
) -> dict | None:
    """Clone a voice by uploading a local audio file (WAV/MP3/M4A)."""
    with open(file_path, "rb") as f:
        resp = requests.post(
            f"{BASE_URL}/voices",
            headers=HEADERS,
            files={"file": (os.path.basename(file_path), f)},
            data={
                "display_name": display_name,
                "language": language,
                "denoise": str(denoise).lower(),
            },
        )

    if resp.status_code == 200:
        result = resp.json()
        if result.get("code") == 0:
            data = result["data"]
            print(f"Voice cloned successfully!")
            print(f"  Voice ID   : {data['voice_id']}")
            print(f"  Name       : {data['voice_display_name']}")
            print(f"  Duration   : {data['duration']}s")
            print(f"  Language   : {data.get('language', 'N/A')}")
            return data
    print(f"Clone failed: {resp.status_code} - {resp.text}")
    return None


def clone_voice_from_url(
    audio_url: str,
    display_name: str,
    language: str = "en",
    denoise: bool = True,
) -> dict | None:
    """Clone a voice from a remote audio URL."""
    resp = requests.post(
        f"{BASE_URL}/voices",
        headers=HEADERS,
        data={
            "voice_url": audio_url,
            "display_name": display_name,
            "language": language,
            "denoise": str(denoise).lower(),
        },
    )

    if resp.status_code == 200:
        result = resp.json()
        if result.get("code") == 0:
            data = result["data"]
            print(f"Voice cloned from URL!")
            print(f"  Voice ID: {data['voice_id']}")
            print(f"  Name    : {data['voice_display_name']}")
            return data
    print(f"Clone failed: {resp.status_code} - {resp.text}")
    return None


def tts_with_cloned_voice(voice_id: str, text: str, output_path: str):
    """Generate speech using a cloned voice."""
    resp = requests.post(
        f"{BASE_URL}/text-to-speech",
        headers=HEADERS,
        data={"text": text, "voice_id": voice_id},
    )

    if resp.status_code == 200:
        with open(output_path, "wb") as f:
            f.write(resp.content)
        print(f"Audio saved: {output_path}")
    else:
        print(f"TTS error: {resp.status_code} - {resp.text}")


# ---------------------------------------------------------------------------
# Example 1: Clone from local file
# ---------------------------------------------------------------------------
def example_clone_local():
    print("=== Clone Voice from Local File ===")
    result = clone_voice_from_file(
        file_path="sample_voice.wav",
        display_name="My Custom Voice",
        language="en",
        denoise=True,
    )
    if result:
        tts_with_cloned_voice(
            voice_id=result["voice_id"],
            text="Hello! This is my cloned voice speaking.",
            output_path="cloned_output.wav",
        )


# ---------------------------------------------------------------------------
# Example 2: Clone from URL
# ---------------------------------------------------------------------------
def example_clone_url():
    print("\n=== Clone Voice from URL ===")
    result = clone_voice_from_url(
        audio_url="https://example.com/voice_sample.wav",
        display_name="Remote Voice",
        language="en",
        denoise=True,
    )
    if result:
        tts_with_cloned_voice(
            voice_id=result["voice_id"],
            text="This line was synthesized with a voice cloned from remote audio.",
            output_path="cloned_remote.wav",
        )


if __name__ == "__main__":
    example_clone_local()
    example_clone_url()

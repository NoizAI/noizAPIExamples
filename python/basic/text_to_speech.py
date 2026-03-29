"""
Noiz.ai TTS API - Basic Text-to-Speech Example

Demonstrates:
  - Simple text-to-speech conversion
  - Speed and emotion control
  - Multi-language synthesis
  - Output format selection (WAV/MP3)
  - Duration control and silence trimming
"""

import os
import json
import requests

BASE_URL = "https://noiz.ai/v1"
API_KEY = os.environ.get("NOIZ_API_KEY", "YOUR_API_KEY")

HEADERS = {
    "Authorization": API_KEY,
}


def text_to_speech(
    text: str,
    voice_id: str,
    output_path: str = "output.wav",
    speed: float = 1.0,
    output_format: str = "wav",
    target_lang: str = None,
    emotion: dict = None,
    duration: float = 0,
    trim_silence: bool = False,
    similarity_enh: bool = False,
):
    """Convert text to speech and save the audio file."""
    data = {
        "text": text,
        "voice_id": voice_id,
        "speed": speed,
        "output_format": output_format,
        "trim_silence": trim_silence,
        "similarity_enh": similarity_enh,
    }

    if target_lang:
        data["target_lang"] = target_lang
    if emotion:
        data["emo"] = json.dumps(emotion)
    if duration > 0:
        data["duration"] = duration

    resp = requests.post(
        f"{BASE_URL}/text-to-speech",
        headers=HEADERS,
        data=data,
    )

    if resp.status_code == 200:
        with open(output_path, "wb") as f:
            f.write(resp.content)

        audio_duration = resp.headers.get("X-Audio-Duration", "unknown")
        print(f"Audio saved to {output_path} (duration: {audio_duration}s)")
        return output_path
    else:
        print(f"Error {resp.status_code}: {resp.text}")
        return None


# ---------------------------------------------------------------------------
# Example 1: Basic TTS
# ---------------------------------------------------------------------------
def example_basic():
    print("=== Example 1: Basic Text-to-Speech ===")
    text_to_speech(
        text="Hello! Welcome to Noiz AI, the next generation text-to-speech platform.",
        voice_id="YOUR_VOICE_ID",
        output_path="output_basic.wav",
    )


# ---------------------------------------------------------------------------
# Example 2: Spanish TTS with speed control (common US localization path)
# ---------------------------------------------------------------------------
def example_spanish_with_speed():
    print("\n=== Example 2: Spanish TTS with speed control ===")
    text_to_speech(
        text="Hola. Bienvenido a Noiz AI: voz natural para tu producto.",
        voice_id="YOUR_VOICE_ID",
        output_path="output_spanish.wav",
        speed=1.1,
        target_lang="es",
    )


# ---------------------------------------------------------------------------
# Example 3: TTS with emotion
# ---------------------------------------------------------------------------
def example_with_emotion():
    print("\n=== Example 3: TTS with Emotion ===")
    text_to_speech(
        text="I can't believe we won the championship! This is the best day of my life!",
        voice_id="YOUR_VOICE_ID",
        output_path="output_emotion.wav",
        emotion={"Surprise": 0.7, "Happiness": 0.8},
    )


# ---------------------------------------------------------------------------
# Example 4: MP3 output with silence trimming
# ---------------------------------------------------------------------------
def example_mp3_trimmed():
    print("\n=== Example 4: MP3 Output with Silence Trimming ===")
    text_to_speech(
        text="This audio is exported as MP3 with leading and trailing silence removed.",
        voice_id="YOUR_VOICE_ID",
        output_path="output_trimmed.mp3",
        output_format="mp3",
        trim_silence=True,
    )


# ---------------------------------------------------------------------------
# Example 5: Duration-controlled TTS (fit to a video segment)
# ---------------------------------------------------------------------------
def example_duration_control():
    print("\n=== Example 5: Duration-Controlled TTS ===")
    text_to_speech(
        text="This sentence will be generated to fit exactly five seconds of audio.",
        voice_id="YOUR_VOICE_ID",
        output_path="output_duration.wav",
        duration=5.0,
    )


if __name__ == "__main__":
    example_basic()
    example_spanish_with_speed()
    example_with_emotion()
    example_mp3_trimmed()
    example_duration_control()

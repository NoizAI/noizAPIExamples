"""
Noiz.ai TTS API - Smart Assistant / IoT Voice Integration

Use Case: Smart home devices, IoT hubs, and voice assistants that need
natural-sounding TTS for user interactions.

Features demonstrated:
  - Fast TTS for conversational responses
  - Context-aware emotion selection
  - Device notification voices
  - Multi-room / multi-device voice coordination
"""

import os
import json
import requests

BASE_URL = "https://noiz.ai/v1"
API_KEY = os.environ.get("NOIZ_API_KEY", "YOUR_API_KEY")
HEADERS = {"Authorization": API_KEY}


def assistant_speak(
    text: str,
    voice_id: str,
    emotion: dict = None,
    speed: float = 1.0,
    output_format: str = "wav",
) -> bytes | None:
    """Generate assistant speech optimized for smart devices."""
    data = {
        "text": text,
        "voice_id": voice_id,
        "speed": speed,
        "output_format": output_format,
        "trim_silence": True,
    }
    if emotion:
        data["emo"] = json.dumps(emotion)

    resp = requests.post(f"{BASE_URL}/text-to-speech", headers=HEADERS, data=data)
    if resp.status_code == 200:
        return resp.content
    print(f"Error: {resp.status_code}")
    return None


def save_audio(audio: bytes, path: str):
    if audio:
        with open(path, "wb") as f:
            f.write(audio)
        print(f"  → {path} ({len(audio)} bytes)")


# ---------------------------------------------------------------------------
# Example 1: Smart home daily routine announcements
# ---------------------------------------------------------------------------
def example_daily_routine():
    print("=== Smart Home: Daily Routine ===\n")
    voice_id = "YOUR_VOICE_ID"

    announcements = [
        ("Good morning. It is seven a.m. Clear skies today with a high of seventy-three degrees.", {"Happiness": 0.4}),
        ("Reminder: you have a video call at eight thirty.", None),
        ("It is lunch time. Based on your fridge, a simple omelet would work well today.", {"Happiness": 0.3}),
        ("Your package arrived at the front desk. Pickup code is six-two-eight.", None),
        ("Good night. I have turned off the lights and set the thermostat to seventy-two degrees.", {"Happiness": 0.2}),
    ]

    for i, (text, emotion) in enumerate(announcements):
        audio = assistant_speak(text, voice_id, emotion=emotion)
        save_audio(audio, f"assistant_routine_{i}.wav")


# ---------------------------------------------------------------------------
# Example 2: Smart device alerts and notifications
# ---------------------------------------------------------------------------
def example_alerts():
    print("\n=== Smart Home: Alerts ===\n")
    voice_id = "YOUR_VOICE_ID"

    alerts = {
        "security": {
            "text": "Security alert: the front door opened unexpectedly. Please confirm it was you.",
            "emotion": {"Fear": 0.3},
            "speed": 1.1,
        },
        "appliance": {
            "text": "Your washer has finished. Please move clothes to the dryer.",
            "emotion": None,
            "speed": 1.0,
        },
        "energy": {
            "text": "Heads up: power usage is high today. Consider turning off unused devices.",
            "emotion": None,
            "speed": 1.0,
        },
    }

    for alert_type, config in alerts.items():
        print(f"  [{alert_type}] {config['text'][:30]}...")
        audio = assistant_speak(
            config["text"],
            voice_id,
            emotion=config["emotion"],
            speed=config["speed"],
        )
        save_audio(audio, f"alert_{alert_type}.wav")


# ---------------------------------------------------------------------------
# Example 3: Voice assistant conversation
# ---------------------------------------------------------------------------
def example_conversation():
    print("\n=== Voice Assistant Conversation ===\n")
    voice_id = "YOUR_VOICE_ID"

    responses = [
        "Sure — I will look up restaurants near you.",
        "There are three highly rated spots within one mile. The first is a farm-to-table place with four point eight stars.",
        "I booked a table for two at seven p.m. tonight. I sent the address to your phone.",
        "You are welcome. Enjoy your meal.",
    ]

    for i, text in enumerate(responses):
        audio = assistant_speak(text, voice_id)
        save_audio(audio, f"conversation_{i}.wav")


if __name__ == "__main__":
    example_daily_routine()
    example_alerts()
    example_conversation()

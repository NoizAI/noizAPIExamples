"""
Noiz.ai TTS API - Robot Voice Service

Use Case: Robot manufacturers integrating TTS for service robots,
educational robots, companion robots, and industrial robots.

Features demonstrated:
  - Low-latency TTS for real-time conversation
  - Custom robot persona voices via cloning
  - Multi-language support for international deployments
  - Emotion-aware responses for companion robots
  - Caching strategy for frequently used phrases
"""

import os
import json
import hashlib
import time
import requests

BASE_URL = "https://noiz.ai/v1"
API_KEY = os.environ.get("NOIZ_API_KEY", "YOUR_API_KEY")
HEADERS = {"Authorization": API_KEY}


class RobotTTSService:
    """TTS service layer for robot integration."""

    def __init__(self, voice_id: str, language: str = "zh", cache_dir: str = ".tts_cache"):
        self.voice_id = voice_id
        self.language = language
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)

    def _cache_key(self, text: str, emotion: dict = None) -> str:
        raw = f"{text}|{self.voice_id}|{json.dumps(emotion or {}, sort_keys=True)}"
        return hashlib.md5(raw.encode()).hexdigest()

    def _get_cached(self, key: str) -> bytes | None:
        path = os.path.join(self.cache_dir, f"{key}.wav")
        if os.path.exists(path):
            with open(path, "rb") as f:
                return f.read()
        return None

    def _save_cache(self, key: str, audio: bytes):
        path = os.path.join(self.cache_dir, f"{key}.wav")
        with open(path, "wb") as f:
            f.write(audio)

    def speak(self, text: str, emotion: dict = None, use_cache: bool = True) -> bytes | None:
        """
        Generate speech audio. Returns WAV bytes.
        Caches results for repeated phrases (greetings, confirmations, etc.).
        """
        cache_key = self._cache_key(text, emotion)

        if use_cache:
            cached = self._get_cached(cache_key)
            if cached:
                return cached

        data = {
            "text": text,
            "voice_id": self.voice_id,
            "target_lang": self.language,
            "output_format": "wav",
            "trim_silence": True,
        }
        if emotion:
            data["emo"] = json.dumps(emotion)

        resp = requests.post(f"{BASE_URL}/text-to-speech", headers=HEADERS, data=data)

        if resp.status_code == 200:
            audio = resp.content
            if use_cache:
                self._save_cache(cache_key, audio)
            return audio

        print(f"TTS error: {resp.status_code} - {resp.text}")
        return None

    def preload_phrases(self, phrases: list):
        """Pre-generate and cache common phrases for instant playback."""
        print(f"Pre-loading {len(phrases)} phrases...")
        for phrase_config in phrases:
            text = phrase_config["text"]
            emotion = phrase_config.get("emotion")
            audio = self.speak(text, emotion=emotion, use_cache=True)
            status = "OK" if audio else "FAIL"
            print(f"  [{status}] {text[:40]}")
            time.sleep(0.3)
        print("Pre-loading complete.")


# ---------------------------------------------------------------------------
# Example 1: Service Robot (reception / hospitality)
# ---------------------------------------------------------------------------
def example_service_robot():
    print("=== Service robot: hotel reception ===\n")

    tts = RobotTTSService(voice_id="YOUR_VOICE_ID", language="en")

    common_phrases = [
        {"text": "Welcome! How may I help you today?"},
        {"text": "One moment — I will take care of that right away."},
        {"text": "Your room is on the third floor, number three zero eight. The elevators are to your left."},
        {"text": "Enjoy your stay. Call me anytime if you need anything."},
        {"text": "Thank you for visiting. We hope to see you again soon!", "emotion": {"Happiness": 0.5}},
    ]

    tts.preload_phrases(common_phrases)

    # Simulate real-time interaction
    print("\n[Real-time interaction]")
    audio = tts.speak("Welcome! How may I help you today?")
    print(f"  Greeting audio: {len(audio)} bytes (from cache)")

    audio = tts.speak("Your standard room is ready. Please follow me.")
    print(f"  Dynamic response: {len(audio)} bytes (freshly generated)")


# ---------------------------------------------------------------------------
# Example 2: Educational robot
# ---------------------------------------------------------------------------
def example_education_robot():
    print("\n=== Educational robot ===\n")

    tts = RobotTTSService(voice_id="YOUR_VOICE_ID", language="en")

    lessons = [
        {"text": "Hello everyone! Today we will practice the alphabet.", "emotion": {"Happiness": 0.6}},
        {"text": "A is for Apple. Say it with me: Apple!"},
        {"text": "Excellent work! That sounded great!", "emotion": {"Happiness": 0.8, "Surprise": 0.3}},
        {"text": "B is for Bear. One more time: Bear!"},
        {"text": "You are doing amazing. Let's keep going.", "emotion": {"Happiness": 0.7}},
    ]

    for lesson in lessons:
        audio = tts.speak(lesson["text"], emotion=lesson.get("emotion"))
        if audio:
            print(f"  Generated: {lesson['text'][:40]}... ({len(audio)} bytes)")
        time.sleep(0.3)


# ---------------------------------------------------------------------------
# Example 3: Companion robot (home care)
# ---------------------------------------------------------------------------
def example_companion_robot():
    print("\n=== Companion robot: home care ===\n")

    tts = RobotTTSService(voice_id="YOUR_VOICE_ID", language="en")

    # Emotion-aware daily interactions
    interactions = [
        {
            "context": "Morning greeting",
            "text": "Good morning! It is a beautiful day. Would you like to take a short walk?",
            "emotion": {"Happiness": 0.6},
        },
        {
            "context": "Medication reminder",
            "text": "It is two p.m. Time for your medication. Please have a sip of water first.",
            "emotion": {},
        },
        {
            "context": "Emergency alert",
            "text": "I detected something unusual. I have notified your family. Stay calm — help is on the way.",
            "emotion": {"Fear": 0.2},
        },
        {
            "context": "Bedtime",
            "text": "Good night. Sleep well. I will see you tomorrow.",
            "emotion": {"Happiness": 0.3, "Sadness": 0.1},
        },
    ]

    for item in interactions:
        print(f"  [{item['context']}]")
        audio = tts.speak(item["text"], emotion=item.get("emotion"))
        if audio:
            print(f"    → {item['text'][:40]}... ({len(audio)} bytes)")
        time.sleep(0.3)


# ---------------------------------------------------------------------------
# Example 4: Multi-language robot (international deployment)
# ---------------------------------------------------------------------------
def example_multilang_robot():
    print("\n=== Multi-Language Robot ===\n")

    greetings = {
        "es": ("YOUR_ES_VOICE_ID", "Bienvenido. En que puedo ayudarle?"),
        "en": ("YOUR_EN_VOICE_ID", "Hello, welcome! How can I help you today?"),
    }

    for lang, (voice_id, text) in greetings.items():
        tts = RobotTTSService(voice_id=voice_id, language=lang)
        audio = tts.speak(text)
        if audio:
            print(f"  [{lang.upper()}] {text} → {len(audio)} bytes")
        time.sleep(0.3)


if __name__ == "__main__":
    example_service_robot()
    example_education_robot()
    example_companion_robot()
    example_multilang_robot()

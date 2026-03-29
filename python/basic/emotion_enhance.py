"""
Noiz.ai TTS API - Emotion Enhancement Example

Demonstrates:
  - Automatically annotate text with emotions
  - Use the enhanced text for more expressive TTS output
  - Compare neutral vs. emotion-enhanced speech
"""

import os
import requests

BASE_URL = "https://noiz.ai/v1"
API_KEY = os.environ.get("NOIZ_API_KEY", "YOUR_API_KEY")

HEADERS = {
    "Authorization": API_KEY,
}


def enhance_emotion(text: str) -> str | None:
    """Add automatic emotion annotations to text."""
    resp = requests.post(
        f"{BASE_URL}/emotion-enhance",
        headers={**HEADERS, "Content-Type": "application/json"},
        json={"text": text},
    )

    if resp.status_code == 200:
        result = resp.json()
        if result.get("code") == 0:
            enhanced = result["data"]["emotion_enhance"]
            print(f"Original : {text}")
            print(f"Enhanced : {enhanced}")
            return enhanced
    print(f"Error: {resp.status_code} - {resp.text}")
    return None


def tts(text: str, voice_id: str, output_path: str):
    """Generate speech from text."""
    resp = requests.post(
        f"{BASE_URL}/text-to-speech",
        headers=HEADERS,
        data={"text": text, "voice_id": voice_id},
    )
    if resp.status_code == 200:
        with open(output_path, "wb") as f:
            f.write(resp.content)
        print(f"Saved: {output_path}")


# ---------------------------------------------------------------------------
# Example: Compare neutral vs. emotion-enhanced TTS
# ---------------------------------------------------------------------------
def example_compare():
    voice_id = "YOUR_VOICE_ID"
    text = "I just received the news that our team won the competition. Everyone worked so hard for this moment."

    print("=== Emotion Enhancement Comparison ===\n")

    # Step 1: Generate neutral TTS
    print("[Neutral]")
    tts(text, voice_id, "neutral_output.wav")

    # Step 2: Enhance text with emotions
    print("\n[Emotion-Enhanced]")
    enhanced_text = enhance_emotion(text)

    # Step 3: Generate emotion-enhanced TTS
    if enhanced_text:
        tts(enhanced_text, voice_id, "emotion_output.wav")
        print("\nCompare the two audio files to hear the difference!")


# ---------------------------------------------------------------------------
# Example: Batch emotion enhancement
# ---------------------------------------------------------------------------
def example_batch():
    print("\n=== Batch Emotion Enhancement ===\n")

    sentences = [
        "The sunset over the ocean was absolutely breathtaking.",
        "I'm so sorry for your loss. Words cannot express how I feel.",
        "Watch out! There's a car coming from the left!",
        "Happy birthday! May all your wishes come true!",
    ]

    for i, sentence in enumerate(sentences):
        print(f"--- Sentence {i + 1} ---")
        enhance_emotion(sentence)
        print()


if __name__ == "__main__":
    example_compare()
    example_batch()

"""
Noiz.ai TTS API - Content Creation & Short Video

Use Case: Short video creators, podcasters, and social media content
producers who need voiceovers for their content.

Features demonstrated:
  - Video narration voice generation
  - Multi-character dialogue for storytelling
  - Batch production for content series
  - Emotion-enhanced storytelling
"""

import os
import json
import time
import requests

BASE_URL = "https://noiz.ai/v1"
API_KEY = os.environ.get("NOIZ_API_KEY", "YOUR_API_KEY")
HEADERS = {"Authorization": API_KEY}


def create_voiceover(
    text: str,
    voice_id: str,
    output_path: str,
    speed: float = 1.0,
    emotion: dict = None,
    output_format: str = "mp3",
    target_lang: str = None,
):
    """Generate a voiceover clip for content creation."""
    data = {
        "text": text,
        "voice_id": voice_id,
        "speed": speed,
        "output_format": output_format,
        "trim_silence": True,
    }
    if emotion:
        data["emo"] = json.dumps(emotion)
    if target_lang:
        data["target_lang"] = target_lang

    resp = requests.post(f"{BASE_URL}/text-to-speech", headers=HEADERS, data=data)

    if resp.status_code == 200:
        with open(output_path, "wb") as f:
            f.write(resp.content)
        duration = resp.headers.get("X-Audio-Duration", "?")
        print(f"  → {output_path} (duration: {duration}s)")
        return True
    print(f"  Error: {resp.status_code}")
    return False


# ---------------------------------------------------------------------------
# Example 1: YouTube-style tech review narration
# ---------------------------------------------------------------------------
def example_tech_review():
    print("=== Tech review narration ===\n")

    voice_id = "YOUR_VOICE_ID"
    output_dir = "tech_review"
    os.makedirs(output_dir, exist_ok=True)

    script = [
        ("intro", "Hey everyone, welcome back to the channel. Today we are reviewing a product a lot of you asked about.", None),
        ("feature1", "First, the design. It uses a unibody aluminum shell and feels great in the hand.", None),
        ("feature2", "On performance, the new chip crushes our benchmark suite.", {"Surprise": 0.3}),
        ("conclusion", "Bottom line: this one is easy to recommend. Thanks for watching — see you next time.", {"Happiness": 0.4}),
    ]

    for tag, text, emotion in script:
        create_voiceover(
            text=text,
            voice_id=voice_id,
            output_path=os.path.join(output_dir, f"{tag}.mp3"),
            emotion=emotion,
            target_lang="en",
        )
        time.sleep(0.3)


# ---------------------------------------------------------------------------
# Example 2: Story-telling with multiple characters
# ---------------------------------------------------------------------------
def example_story_telling():
    print("\n=== Story-Telling: Multi-Character ===\n")

    narrator_voice = "YOUR_NARRATOR_VOICE_ID"
    char_a_voice = "YOUR_CHAR_A_VOICE_ID"
    char_b_voice = "YOUR_CHAR_B_VOICE_ID"

    output_dir = "story_telling"
    os.makedirs(output_dir, exist_ok=True)

    story = [
        {
            "role": "narrator",
            "voice_id": narrator_voice,
            "text": "Late at night, in a quiet downtown cafe, two strangers began a conversation that would change everything.",
            "emotion": {"Sadness": 0.2},
        },
        {
            "role": "character_a",
            "voice_id": char_a_voice,
            "text": "Do you believe in fate?",
            "emotion": {"Sadness": 0.3},
        },
        {
            "role": "character_b",
            "voice_id": char_b_voice,
            "text": "No. I only believe in the choices I make.",
            "emotion": {"Anger": 0.2},
        },
        {
            "role": "character_a",
            "voice_id": char_a_voice,
            "text": "What if I told you that you being here tonight was not an accident?",
            "emotion": {"Surprise": 0.4},
        },
        {
            "role": "narrator",
            "voice_id": narrator_voice,
            "text": "Wind rattled the windows. The lights flickered once. The story had only just begun.",
            "emotion": {"Fear": 0.3},
        },
    ]

    for i, line in enumerate(story):
        print(f"  [{line['role']}] {line['text'][:30]}...")
        create_voiceover(
            text=line["text"],
            voice_id=line["voice_id"],
            output_path=os.path.join(output_dir, f"{i:02d}_{line['role']}.mp3"),
            emotion=line.get("emotion"),
            target_lang="en",
        )
        time.sleep(0.3)


# ---------------------------------------------------------------------------
# Example 3: Batch production for a content series
# ---------------------------------------------------------------------------
def example_batch_production():
    print("\n=== Batch Production: Daily Tips Series ===\n")

    voice_id = "YOUR_VOICE_ID"
    output_dir = "daily_tips"
    os.makedirs(output_dir, exist_ok=True)

    tips = [
        "Daily tip: aim for eight glasses of water to stay sharp and hydrated.",
        "Daily tip: ten minutes of stretching in the morning can boost your whole day.",
        "Daily tip: power down screens an hour before bed for better sleep.",
        "Daily tip: more vegetables, fewer fried foods — your body will thank you.",
        "Daily tip: fifteen minutes of reading a day adds up to about twenty books a year.",
    ]

    for i, tip in enumerate(tips):
        print(f"  Day {i+1}: {tip[:30]}...")
        create_voiceover(
            text=tip,
            voice_id=voice_id,
            output_path=os.path.join(output_dir, f"day_{i+1:02d}.mp3"),
            target_lang="en",
        )
        time.sleep(0.3)

    print(f"\n{len(tips)} episodes generated in {output_dir}/")


if __name__ == "__main__":
    example_tech_review()
    example_story_telling()
    example_batch_production()

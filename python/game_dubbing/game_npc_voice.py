"""
Noiz.ai TTS API - Game NPC Voice System

Use Case: Game studios that need to generate character dialogue audio
for NPCs, quest givers, narrators, and dynamic in-game events.

Features demonstrated:
  - Character-specific voices via voice cloning
  - Emotion-driven dialogue (angry villain, cheerful shopkeeper, etc.)
  - Batch dialogue generation from script files
  - Quality preset control for different game contexts
"""

import os
import json
import time
import requests

BASE_URL = "https://noiz.ai/v1"
API_KEY = os.environ.get("NOIZ_API_KEY", "YOUR_API_KEY")
HEADERS = {"Authorization": API_KEY}


class GameCharacter:
    """Represents a game character with a unique voice."""

    def __init__(self, name: str, voice_id: str, default_emotion: dict = None, language: str = "en"):
        self.name = name
        self.voice_id = voice_id
        self.default_emotion = default_emotion or {}
        self.language = language


def generate_dialogue(
    character: GameCharacter,
    text: str,
    output_path: str,
    emotion_override: dict = None,
    speed: float = 1.0,
):
    """Generate a single dialogue line for a game character."""
    emotion = emotion_override or character.default_emotion

    data = {
        "text": text,
        "voice_id": character.voice_id,
        "speed": speed,
        "output_format": "wav",
        "trim_silence": True,
        "target_lang": character.language,
    }
    if emotion:
        data["emo"] = json.dumps(emotion)

    resp = requests.post(f"{BASE_URL}/text-to-speech", headers=HEADERS, data=data)

    if resp.status_code == 200:
        with open(output_path, "wb") as f:
            f.write(resp.content)
        duration = resp.headers.get("X-Audio-Duration", "?")
        print(f"  [{character.name}] {text[:50]}... → {output_path} ({duration}s)")
        return True
    print(f"  Error for {character.name}: {resp.status_code}")
    return False


def batch_generate_script(script: list, output_dir: str):
    """
    Generate audio for an entire dialogue script.

    script format:
      [{"character": GameCharacter, "text": "...", "emotion": {...}}, ...]
    """
    os.makedirs(output_dir, exist_ok=True)

    for i, line in enumerate(script):
        filename = f"{i:04d}_{line['character'].name.lower()}.wav"
        path = os.path.join(output_dir, filename)

        generate_dialogue(
            character=line["character"],
            text=line["text"],
            output_path=path,
            emotion_override=line.get("emotion"),
        )
        time.sleep(0.3)

    print(f"\nScript generation complete! {len(script)} lines saved to {output_dir}/")


# ---------------------------------------------------------------------------
# Example: RPG Quest Dialogue
# ---------------------------------------------------------------------------
def example_rpg_quest():
    print("=== RPG Quest Dialogue Generation ===\n")

    elder = GameCharacter(
        name="Elder_Mira",
        voice_id="YOUR_ELDER_VOICE_ID",
        default_emotion={"Sadness": 0.3},
    )
    knight = GameCharacter(
        name="Knight_Aldric",
        voice_id="YOUR_KNIGHT_VOICE_ID",
        default_emotion={"Anger": 0.2},
    )
    merchant = GameCharacter(
        name="Merchant_Pip",
        voice_id="YOUR_MERCHANT_VOICE_ID",
        default_emotion={"Happiness": 0.5},
    )

    quest_script = [
        {
            "character": elder,
            "text": "Brave adventurer, our village is in grave danger. The ancient seal has been broken.",
            "emotion": {"Sadness": 0.5, "Fear": 0.3},
        },
        {
            "character": knight,
            "text": "I will protect this village with my life. Tell me where the enemy lies.",
            "emotion": {"Anger": 0.4, "Determination": 0.6},
        },
        {
            "character": elder,
            "text": "Travel north, past the Whispering Woods. There you will find the Dark Citadel.",
        },
        {
            "character": merchant,
            "text": "Hey there, hero! Need some potions before your big adventure? I've got a special deal!",
            "emotion": {"Happiness": 0.7, "Surprise": 0.2},
        },
        {
            "character": knight,
            "text": "We march at dawn. May the gods watch over us.",
            "emotion": {"Sadness": 0.2},
        },
    ]

    batch_generate_script(quest_script, output_dir="rpg_quest_audio")


# ---------------------------------------------------------------------------
# Example: Dynamic combat barks (short phrases during gameplay)
# ---------------------------------------------------------------------------
def example_combat_barks():
    print("\n=== Combat Bark Generation ===\n")

    warrior = GameCharacter(
        name="Warrior",
        voice_id="YOUR_WARRIOR_VOICE_ID",
    )

    barks = [
        ("For honor!", {"Anger": 0.8}),
        ("Take this!", {"Anger": 0.6, "Surprise": 0.3}),
        ("I won't fall here!", {"Fear": 0.3, "Anger": 0.5}),
        ("Victory is ours!", {"Happiness": 0.8}),
        ("Retreat! Fall back!", {"Fear": 0.6}),
        ("Heal me, quickly!", {"Fear": 0.4, "Sadness": 0.3}),
    ]

    os.makedirs("combat_barks", exist_ok=True)
    for i, (text, emotion) in enumerate(barks):
        generate_dialogue(
            character=warrior,
            text=text,
            output_path=f"combat_barks/bark_{i:02d}.wav",
            emotion_override=emotion,
            speed=1.1,
        )
        time.sleep(0.3)


# ---------------------------------------------------------------------------
# Example: Fantasy RPG (mentor and apprentice)
# ---------------------------------------------------------------------------
def example_fantasy_rpg():
    print("\n=== Fantasy RPG voice lines ===\n")

    master = GameCharacter(
        name="Archmage_Elara",
        voice_id="YOUR_MASTER_VOICE_ID",
        language="en",
    )
    disciple = GameCharacter(
        name="Apprentice_Kai",
        voice_id="YOUR_DISCIPLE_VOICE_ID",
        language="en",
    )

    script = [
        {
            "character": master,
            "text": "The path of the arcane is long and lonely. Are you truly ready?",
            "emotion": {"Sadness": 0.2},
        },
        {
            "character": disciple,
            "text": "Master, I am resolved. I will follow you and learn the old ways.",
            "emotion": {"Happiness": 0.3},
        },
        {
            "character": master,
            "text": "Good. From this day you are the seventh apprentice of our order. "
            "Keep your mind steady.",
            "emotion": {"Happiness": 0.4},
        },
    ]

    batch_generate_script(script, output_dir="fantasy_rpg_audio")


if __name__ == "__main__":
    example_rpg_quest()
    example_combat_barks()
    example_fantasy_rpg()

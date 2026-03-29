"""
Noiz.ai TTS API - Education & Language Learning

Use Case: EdTech platforms, language learning apps, and e-learning
systems that need natural pronunciation for teaching materials.

Features demonstrated:
  - Multi-language pronunciation with speed control
  - Vocabulary drill audio generation
  - Dialogue practice with multiple speakers
  - Course content narration
"""

import os
import json
import time
import requests

BASE_URL = "https://noiz.ai/v1"
API_KEY = os.environ.get("NOIZ_API_KEY", "YOUR_API_KEY")
HEADERS = {"Authorization": API_KEY}


def generate_pronunciation(
    text: str,
    voice_id: str,
    language: str,
    speed: float = 0.85,
    output_path: str = "pronunciation.wav",
) -> bool:
    """Generate clear pronunciation audio at a slower speed for learning."""
    resp = requests.post(
        f"{BASE_URL}/text-to-speech",
        headers=HEADERS,
        data={
            "text": text,
            "voice_id": voice_id,
            "speed": speed,
            "target_lang": language,
            "output_format": "wav",
            "trim_silence": True,
        },
    )
    if resp.status_code == 200:
        with open(output_path, "wb") as f:
            f.write(resp.content)
        return True
    return False


# ---------------------------------------------------------------------------
# Example 1: English vocabulary drill
# ---------------------------------------------------------------------------
def example_vocabulary_drill():
    print("=== English Vocabulary Drill ===\n")

    voice_id = "YOUR_EN_VOICE_ID"
    output_dir = "vocab_drill"
    os.makedirs(output_dir, exist_ok=True)

    vocabulary = [
        {"word": "Entrepreneur", "sentence": "She became a successful entrepreneur at the age of twenty-five."},
        {"word": "Algorithm", "sentence": "The algorithm processes millions of data points every second."},
        {"word": "Sustainability", "sentence": "Sustainability is key to the future of our planet."},
        {"word": "Collaborate", "sentence": "Teams that collaborate effectively achieve better results."},
        {"word": "Innovation", "sentence": "Innovation drives progress in every industry."},
    ]

    for i, item in enumerate(vocabulary):
        # Slow pronunciation of the word
        print(f"  {item['word']}")
        generate_pronunciation(
            text=item["word"],
            voice_id=voice_id,
            language="en",
            speed=0.7,
            output_path=os.path.join(output_dir, f"{i:02d}_word_{item['word'].lower()}.wav"),
        )

        # Example sentence at normal speed
        generate_pronunciation(
            text=item["sentence"],
            voice_id=voice_id,
            language="en",
            speed=0.9,
            output_path=os.path.join(output_dir, f"{i:02d}_sentence_{item['word'].lower()}.wav"),
        )
        time.sleep(0.3)

    print(f"\nVocabulary drill generated: {output_dir}/")


# ---------------------------------------------------------------------------
# Example 2: Spanish phrases for English-speaking learners
# ---------------------------------------------------------------------------
def example_spanish_learning():
    print("\n=== Spanish language learning (EN → ES) ===\n")

    es_voice = "YOUR_ES_VOICE_ID"
    en_voice = "YOUR_EN_VOICE_ID"
    output_dir = "spanish_lessons"
    os.makedirs(output_dir, exist_ok=True)

    lessons = [
        {"spanish": "Hola", "english": "Hello"},
        {"spanish": "Gracias", "english": "Thank you"},
        {"spanish": "Lo siento", "english": "Sorry"},
        {"spanish": "Adiós", "english": "Goodbye"},
        {"spanish": "Te quiero", "english": "I love you"},
    ]

    for i, lesson in enumerate(lessons):
        print(f"  Lesson {i+1}: {lesson['spanish']} ({lesson['english']})")

        generate_pronunciation(
            text=f"In Spanish, {lesson['english']} is: {lesson['spanish']}. Repeat after me.",
            voice_id=en_voice,
            language="en",
            speed=0.9,
            output_path=os.path.join(output_dir, f"{i:02d}_explanation.wav"),
        )

        generate_pronunciation(
            text=lesson["spanish"],
            voice_id=es_voice,
            language="es",
            speed=0.6,
            output_path=os.path.join(output_dir, f"{i:02d}_slow.wav"),
        )

        generate_pronunciation(
            text=lesson["spanish"],
            voice_id=es_voice,
            language="es",
            speed=1.0,
            output_path=os.path.join(output_dir, f"{i:02d}_normal.wav"),
        )
        time.sleep(0.3)

    print(f"\nSpanish lessons generated: {output_dir}/")


# ---------------------------------------------------------------------------
# Example 3: Dialogue practice (two speakers, US restaurant)
# ---------------------------------------------------------------------------
def example_dialogue_practice():
    print("\n=== Dialogue practice: at a restaurant ===\n")

    speaker_a = "YOUR_VOICE_A_ID"
    speaker_b = "YOUR_VOICE_B_ID"
    output_dir = "dialogue_practice"
    os.makedirs(output_dir, exist_ok=True)

    dialogue = [
        ("A", speaker_a, "Hi, welcome in. How many in your party?"),
        ("B", speaker_b, "Two, please. Do you have a table by the window?"),
        ("A", speaker_a, "We do. Right this way — here are your menus."),
        ("B", speaker_b, "Thanks. What is your signature dish on the menu?"),
        ("A", speaker_a, "Our grilled salmon and the ribeye are the most popular tonight."),
        ("B", speaker_b, "I'll take the salmon and a side salad, please."),
        ("A", speaker_a, "Perfect. I'll get that started for you."),
    ]

    for i, (role, voice_id, text) in enumerate(dialogue):
        print(f"  [{role}] {text}")
        generate_pronunciation(
            text=text,
            voice_id=voice_id,
            language="en",
            speed=0.9,
            output_path=os.path.join(output_dir, f"{i:02d}_{role.lower()}.wav"),
        )
        time.sleep(0.3)

    print(f"\nDialogue practice generated: {output_dir}/")


# ---------------------------------------------------------------------------
# Example 4: Course content narration
# ---------------------------------------------------------------------------
def example_course_narration():
    print("\n=== Course Content Narration ===\n")

    voice_id = "YOUR_VOICE_ID"

    course_sections = [
        {
            "title": "Introduction to Machine Learning",
            "text": (
                "Machine learning is a subset of artificial intelligence that enables "
                "systems to learn and improve from experience without being explicitly "
                "programmed. In this course, we will explore three main types of machine "
                "learning: supervised learning, unsupervised learning, and reinforcement learning."
            ),
        },
        {
            "title": "Supervised Learning",
            "text": (
                "Supervised learning is the most common type of machine learning. "
                "In supervised learning, the algorithm learns from labeled training data, "
                "and makes predictions based on that data. Common algorithms include "
                "linear regression, decision trees, and neural networks."
            ),
        },
    ]

    output_dir = "course_audio"
    os.makedirs(output_dir, exist_ok=True)

    for i, section in enumerate(course_sections):
        print(f"  Section: {section['title']}")
        generate_pronunciation(
            text=section["text"],
            voice_id=voice_id,
            language="en",
            speed=0.95,
            output_path=os.path.join(output_dir, f"section_{i:02d}.mp3"),
        )
        time.sleep(0.3)


if __name__ == "__main__":
    example_vocabulary_drill()
    example_spanish_learning()
    example_dialogue_practice()
    example_course_narration()

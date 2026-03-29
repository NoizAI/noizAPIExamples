"""
Noiz.ai TTS API - Audiobook Generator

Use Case: Audiobook production platforms and publishers that convert
long-form text content into professional audiobooks.

Features demonstrated:
  - Chapter-by-chapter processing of long texts
  - Narrator voice cloning for consistent quality
  - Emotion enhancement for dramatic passages
  - Multi-narrator books (fiction with multiple characters)
  - Batch WAV/MP3 generation
"""

import os
import json
import time
import requests

BASE_URL = "https://noiz.ai/v1"
API_KEY = os.environ.get("NOIZ_API_KEY", "YOUR_API_KEY")
HEADERS = {"Authorization": API_KEY}

MAX_CHARS = 5000


def split_text(text: str, max_length: int = MAX_CHARS) -> list:
    """Split long text into chunks, breaking at sentence boundaries."""
    chunks = []
    delimiters = ["。", ".", "！", "!", "？", "?", "；", ";", "\n"]

    while len(text) > max_length:
        split_pos = max_length
        for d in delimiters:
            pos = text.rfind(d, 0, max_length)
            if pos > max_length // 2:
                split_pos = pos + len(d)
                break
        chunks.append(text[:split_pos].strip())
        text = text[split_pos:].strip()

    if text:
        chunks.append(text)
    return chunks


def enhance_emotion(text: str) -> str:
    """Add emotion annotations for more expressive narration."""
    resp = requests.post(
        f"{BASE_URL}/emotion-enhance",
        headers={**HEADERS, "Content-Type": "application/json"},
        json={"text": text},
    )
    if resp.status_code == 200 and resp.json().get("code") == 0:
        return resp.json()["data"]["emotion_enhance"]
    return text


def generate_audio(text: str, voice_id: str, output_format: str = "mp3", speed: float = 0.95) -> bytes | None:
    """Generate narration audio for a text chunk."""
    resp = requests.post(
        f"{BASE_URL}/text-to-speech",
        headers=HEADERS,
        data={
            "text": text,
            "voice_id": voice_id,
            "speed": speed,
            "output_format": output_format,
            "trim_silence": True,
            "similarity_enh": True,
        },
    )
    if resp.status_code == 200:
        return resp.content
    print(f"    TTS error: {resp.status_code}")
    return None


def produce_chapter(
    chapter_title: str,
    chapter_text: str,
    voice_id: str,
    output_dir: str,
    chapter_num: int,
    use_emotion: bool = True,
    output_format: str = "mp3",
):
    """Produce audio for a single chapter."""
    chapter_dir = os.path.join(output_dir, f"chapter_{chapter_num:02d}")
    os.makedirs(chapter_dir, exist_ok=True)

    print(f"\n  Chapter {chapter_num}: {chapter_title}")
    print(f"    Text length: {len(chapter_text)} characters")

    # Split into processable chunks
    chunks = split_text(chapter_text)
    print(f"    Split into {len(chunks)} segments")

    for i, chunk in enumerate(chunks):
        if use_emotion:
            chunk = enhance_emotion(chunk)
            time.sleep(0.2)

        audio = generate_audio(chunk, voice_id, output_format=output_format)
        if audio:
            ext = output_format
            path = os.path.join(chapter_dir, f"part_{i:03d}.{ext}")
            with open(path, "wb") as f:
                f.write(audio)
            print(f"    Part {i+1}/{len(chunks)}: {len(chunk)} chars → {path}")

        time.sleep(0.3)

    print(f"    Chapter {chapter_num} complete → {chapter_dir}/")


# ---------------------------------------------------------------------------
# Example 1: Single-narrator audiobook
# ---------------------------------------------------------------------------
def example_single_narrator():
    print("=== Audiobook: Single Narrator ===")

    voice_id = "YOUR_NARRATOR_VOICE_ID"

    book = {
        "title": "The Journey",
        "chapters": [
            {
                "title": "Chapter 1: The Beginning",
                "text": (
                    "It was a cold winter morning when Sarah first arrived at the old mansion. "
                    "The iron gates creaked as she pushed them open, sending a flock of crows "
                    "scattering into the grey sky. She pulled her coat tighter and walked up "
                    "the gravel path, her footsteps crunching in the silence. "
                    "The mansion loomed before her, its windows dark and unwelcoming. "
                    "Yet somewhere inside, she knew the answers she had been searching for "
                    "were waiting."
                ),
            },
            {
                "title": "Chapter 2: The Discovery",
                "text": (
                    "The library was vast, filled with books that smelled of dust and time. "
                    "Sarah ran her fingers along the spines, reading titles in languages "
                    "she couldn't recognize. Then, tucked behind a row of encyclopedias, "
                    "she found it — a leather-bound journal with her grandmother's initials "
                    "embossed in gold. Her hands trembled as she opened the first page."
                ),
            },
        ],
    }

    output_dir = f"audiobook_{book['title'].lower().replace(' ', '_')}"
    for i, chapter in enumerate(book["chapters"], start=1):
        produce_chapter(
            chapter_title=chapter["title"],
            chapter_text=chapter["text"],
            voice_id=voice_id,
            output_dir=output_dir,
            chapter_num=i,
            use_emotion=True,
        )


# ---------------------------------------------------------------------------
# Example 2: Fantasy novel audiobook (serialized fiction)
# ---------------------------------------------------------------------------
def example_fantasy_novel():
    print("\n\n=== Audiobook: fantasy novel (sample chapters) ===")

    voice_id = "YOUR_NARRATOR_VOICE_ID"

    chapters = [
        {
            "title": "Chapter One: The Road Out",
            "text": (
                "The valley had always felt too small for Elias Crane. "
                "At sixteen he shouldered a patched pack and followed the river road north, "
                "toward the grey line of mountains nobody from Millford crossed without a reason. "
                "His mother had pressed a silver compass into his palm. "
                "\"Come back when you know who you are,\" she said. "
                "He did not look back."
            ),
        },
        {
            "title": "Chapter Two: The Academy Gates",
            "text": (
                "The Academy of Vale stood on a cliff above the sea, its towers lost in mist. "
                "Elias climbed the long stair, heart hammering. "
                "A voice called from the gatehouse: \"State your name and your business.\" "
                "He straightened. \"Elias Crane. I am here to learn.\" "
                "The gates groaned open, and the wind tasted like salt and old magic."
            ),
        },
    ]

    for i, chapter in enumerate(chapters, start=1):
        produce_chapter(
            chapter_title=chapter["title"],
            chapter_text=chapter["text"],
            voice_id=voice_id,
            output_dir="audiobook_fantasy",
            chapter_num=i,
            use_emotion=True,
        )


if __name__ == "__main__":
    example_single_narrator()
    example_fantasy_novel()

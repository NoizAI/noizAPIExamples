"""
Noiz.ai TTS API - Short Drama Translation & Dubbing

Use Case: Short drama / web series platforms translating content across
localized tracks (e.g., source language → English) while preserving
the original actors' voice characteristics.

Features demonstrated:
  - Clone original actors' voices
  - Translate and dub scene-by-scene with duration matching
  - Multi-character scene handling
  - Emotion-enhanced dialogue for dramatic effect
"""

import os
import json
import time
import requests

BASE_URL = "https://noiz.ai/v1"
API_KEY = os.environ.get("NOIZ_API_KEY", "YOUR_API_KEY")
HEADERS = {"Authorization": API_KEY}


def clone_actor_voice(actor_audio_url: str, actor_name: str, src_lang: str) -> str | None:
    """Clone an original actor's voice for dubbing."""
    resp = requests.post(
        f"{BASE_URL}/voices",
        headers=HEADERS,
        data={
            "voice_url": actor_audio_url,
            "display_name": f"drama_{actor_name}",
            "language": src_lang,
            "denoise": "true",
        },
    )
    if resp.status_code == 200 and resp.json().get("code") == 0:
        vid = resp.json()["data"]["voice_id"]
        print(f"  Cloned voice for [{actor_name}]: {vid}")
        return vid
    print(f"  Failed to clone voice for {actor_name}")
    return None


def enhance_dialogue_emotion(text: str) -> str:
    """Use the emotion-enhance API for more expressive dubbing."""
    resp = requests.post(
        f"{BASE_URL}/emotion-enhance",
        headers={**HEADERS, "Content-Type": "application/json"},
        json={"text": text},
    )
    if resp.status_code == 200 and resp.json().get("code") == 0:
        return resp.json()["data"]["emotion_enhance"]
    return text


def generate_dubbed_line(
    text: str,
    voice_id: str,
    duration: float,
    target_lang: str,
    use_emotion: bool = True,
) -> bytes | None:
    """Generate a single dubbed dialogue line with duration matching."""
    if use_emotion:
        text = enhance_dialogue_emotion(text)
        time.sleep(0.2)

    resp = requests.post(
        f"{BASE_URL}/text-to-speech",
        headers=HEADERS,
        data={
            "text": text,
            "voice_id": voice_id,
            "duration": duration,
            "target_lang": target_lang,
            "trim_silence": True,
            "output_format": "wav",
        },
    )
    if resp.status_code == 200:
        return resp.content
    return None


def dub_episode(
    episode_script: list,
    actor_voices: dict,
    target_lang: str,
    output_dir: str,
    use_emotion: bool = True,
):
    """
    Dub an entire episode.

    episode_script: [
        {
            "actor": "female_lead",
            "start": 0.0, "end": 3.5,
            "original": "Original line (source language)",
            "translated": "Translated dialogue"
        }, ...
    ]
    actor_voices: {"female_lead": "voice_id_xxx", ...}
    """
    os.makedirs(output_dir, exist_ok=True)

    for i, line in enumerate(episode_script):
        actor = line["actor"]
        voice_id = actor_voices.get(actor)
        if not voice_id:
            print(f"  Skipping line {i}: no voice for actor '{actor}'")
            continue

        duration = line["end"] - line["start"]
        print(f"  [{i+1}/{len(episode_script)}] {actor}: "
              f"{line['translated'][:40]}... ({duration:.1f}s)")

        audio = generate_dubbed_line(
            text=line["translated"],
            voice_id=voice_id,
            duration=duration,
            target_lang=target_lang,
            use_emotion=use_emotion,
        )
        if audio:
            path = os.path.join(output_dir, f"{i:04d}_{actor}.wav")
            with open(path, "wb") as f:
                f.write(audio)

        time.sleep(0.3)

    print(f"\nEpisode dubbed! {len(episode_script)} lines → {output_dir}/")


# ---------------------------------------------------------------------------
# Example: Localized drama dub (foreign show → English)
# ---------------------------------------------------------------------------
def example_localized_drama():
    print("=== Short drama dubbing: localized English track ===\n")

    # Step 1: Clone actors' voices from original audio samples
    print("[Step 1] Cloning actor voices...\n")
    actor_voices = {}

    actors = {
        "female_lead": ("https://example.com/actress_a_sample.wav", "en"),
        "male_lead": ("https://example.com/actor_b_sample.wav", "en"),
        "villain": ("https://example.com/actor_c_sample.wav", "en"),
    }

    for name, (url, lang) in actors.items():
        vid = clone_actor_voice(url, name, lang)
        if vid:
            actor_voices[name] = vid
        else:
            actor_voices[name] = "FALLBACK_VOICE_ID"
        time.sleep(0.5)

    # Step 2: Dub episode from translated script
    print("\n[Step 2] Dubbing episode...\n")
    episode_script = [
        {
            "actor": "female_lead",
            "start": 0.0, "end": 3.2,
            "original": "(Source) Why are you so late? I've been waiting an hour!",
            "translated": "Why are you so late? I've been waiting for you for an hour!",
        },
        {
            "actor": "male_lead",
            "start": 3.5, "end": 6.8,
            "original": "(Source) Sorry — traffic. I brought your favorite cake.",
            "translated": "I'm sorry, there was traffic. I got you your favorite cake.",
        },
        {
            "actor": "female_lead",
            "start": 7.0, "end": 9.5,
            "original": "(Source) Hmph — you think cake fixes this?",
            "translated": "Hmph, you think a cake is enough to make it up to me?",
        },
        {
            "actor": "villain",
            "start": 10.0, "end": 14.0,
            "original": "(Source) Such an interesting couple. Your good days end now.",
            "translated": "What an interesting couple. Too bad your good days are about to end.",
        },
        {
            "actor": "male_lead",
            "start": 14.5, "end": 17.0,
            "original": "(Source) Who are you? What do you want?",
            "translated": "Who are you? What do you want?",
        },
    ]

    dub_episode(
        episode_script=episode_script,
        actor_voices=actor_voices,
        target_lang="en",
        output_dir="drama_en_dub",
        use_emotion=True,
    )


# ---------------------------------------------------------------------------
# Example: Batch episode processing
# ---------------------------------------------------------------------------
def example_batch_episodes():
    print("\n=== Batch Episode Processing ===\n")

    voice_id = "YOUR_VOICE_ID"

    episodes = {
        "ep01": [
            {"actor": "narrator", "start": 0, "end": 5,
             "original": "The story opens in a quiet small town...",
             "translated": "The story takes place in an ordinary small town..."},
        ],
        "ep02": [
            {"actor": "narrator", "start": 0, "end": 4,
             "original": "The next morning, sunlight filled the streets...",
             "translated": "The next morning, sunlight filled the streets..."},
        ],
    }

    for ep_name, script in episodes.items():
        print(f"--- Processing {ep_name} ---")
        dub_episode(
            episode_script=script,
            actor_voices={"narrator": voice_id},
            target_lang="en",
            output_dir=f"drama_batch/{ep_name}",
        )


if __name__ == "__main__":
    example_localized_drama()
    example_batch_episodes()

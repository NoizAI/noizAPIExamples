"""
Noiz.ai TTS API - Voice Management Example

Demonstrates:
  - List custom voices with pagination
  - List built-in system voices
  - Search voices by keyword
  - Get voice details
  - Delete a voice
"""

import os
import requests

BASE_URL = "https://noiz.ai/v1"
API_KEY = os.environ.get("NOIZ_API_KEY", "YOUR_API_KEY")

HEADERS = {
    "Authorization": API_KEY,
}


def list_voices(voice_type: str = "custom", keyword: str = None, skip: int = 0, limit: int = 10):
    """List voices with optional filtering and pagination."""
    params = {
        "voice_type": voice_type,
        "skip": skip,
        "limit": limit,
    }
    if keyword:
        params["keyword"] = keyword

    resp = requests.get(f"{BASE_URL}/voices", headers=HEADERS, params=params)

    if resp.status_code == 200:
        result = resp.json()
        data = result.get("data", {})
        voices = data.get("voices", [])
        total = data.get("total_count", 0)

        print(f"Total voices: {total} (showing {len(voices)})")
        for v in voices:
            print(f"  [{v['voice_id']}] {v['display_name']} ({v['voice_type']})")
        return voices
    else:
        print(f"Error: {resp.status_code} - {resp.text}")
        return []


def get_voice_detail(voice_id: str):
    """Get details for a specific voice."""
    resp = requests.get(f"{BASE_URL}/voices/{voice_id}", headers=HEADERS)

    if resp.status_code == 200:
        result = resp.json()
        voice = result.get("data", {})
        print(f"Voice Detail:")
        print(f"  ID          : {voice.get('voice_id')}")
        print(f"  Name        : {voice.get('display_name')}")
        print(f"  Type        : {voice.get('voice_type')}")
        print(f"  Labels      : {voice.get('labels')}")
        print(f"  Sample URL  : {voice.get('sample')}")
        print(f"  Created     : {voice.get('create_time')}")
        return voice
    elif resp.status_code == 404:
        print(f"Voice {voice_id} not found")
    else:
        print(f"Error: {resp.status_code} - {resp.text}")
    return None


def delete_voice(voice_id: str):
    """Soft-delete a voice."""
    resp = requests.delete(f"{BASE_URL}/voices/{voice_id}", headers=HEADERS)

    if resp.status_code == 200:
        result = resp.json()
        data = result.get("data", {})
        print(f"Voice deleted: {data.get('display_name')} (ID: {data.get('voice_id')})")
        return True
    elif resp.status_code == 404:
        print(f"Voice {voice_id} not found")
    else:
        print(f"Error: {resp.status_code} - {resp.text}")
    return False


# ---------------------------------------------------------------------------
# Example 1: List my custom voices
# ---------------------------------------------------------------------------
def example_list_custom():
    print("=== My Custom Voices ===")
    list_voices(voice_type="custom", limit=20)


# ---------------------------------------------------------------------------
# Example 2: Browse built-in voices
# ---------------------------------------------------------------------------
def example_list_builtin():
    print("\n=== Built-in System Voices ===")
    list_voices(voice_type="built-in", limit=10)


# ---------------------------------------------------------------------------
# Example 3: Search voices
# ---------------------------------------------------------------------------
def example_search():
    print("\n=== Search Voices ===")
    list_voices(voice_type="built-in", keyword="female")


# ---------------------------------------------------------------------------
# Example 4: Get voice detail
# ---------------------------------------------------------------------------
def example_detail():
    print("\n=== Voice Detail ===")
    get_voice_detail("YOUR_VOICE_ID")


# ---------------------------------------------------------------------------
# Example 5: Paginated listing
# ---------------------------------------------------------------------------
def example_pagination():
    print("\n=== Paginated Listing (Page 2) ===")
    list_voices(voice_type="built-in", skip=1, limit=5)


if __name__ == "__main__":
    example_list_custom()
    example_list_builtin()
    example_search()
    example_detail()
    example_pagination()

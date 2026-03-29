"""
Noiz.ai TTS API - IVR (Interactive Voice Response) System

Use Case: Call centers and customer service platforms that need
dynamic voice prompts for phone menus and automated responses.

Features demonstrated:
  - Pre-generated menu prompts
  - Dynamic message composition (e.g., order status, account info)
  - Multi-language phone support
  - MP3 output for telephony systems (8kHz-compatible)
"""

import os
import json
import time
import requests

BASE_URL = "https://noiz.ai/v1"
API_KEY = os.environ.get("NOIZ_API_KEY", "YOUR_API_KEY")
HEADERS = {"Authorization": API_KEY}


def generate_ivr_prompt(text: str, voice_id: str, output_path: str, language: str = "zh"):
    """Generate an IVR prompt audio file."""
    resp = requests.post(
        f"{BASE_URL}/text-to-speech",
        headers=HEADERS,
        data={
            "text": text,
            "voice_id": voice_id,
            "target_lang": language,
            "output_format": "wav",
            "speed": 0.95,
            "trim_silence": True,
        },
    )
    if resp.status_code == 200:
        with open(output_path, "wb") as f:
            f.write(resp.content)
        print(f"  ✓ {output_path}")
        return True
    print(f"  ✗ Error: {resp.status_code}")
    return False


# ---------------------------------------------------------------------------
# Example 1: Generate IVR menu tree
# ---------------------------------------------------------------------------
def example_ivr_menu():
    print("=== IVR Menu Generation ===\n")

    voice_id = "YOUR_VOICE_ID"
    output_dir = "ivr_prompts"
    os.makedirs(output_dir, exist_ok=True)

    menu_prompts = {
        "welcome": "Thank you for calling customer support.",
        "main_menu": (
            "Please choose an option. For order status, press one. "
            "For technical support, press two. "
            "For feedback or complaints, press three. "
            "To speak with an agent, press zero."
        ),
        "order_menu": (
            "Order status menu. "
            "For your most recent order, press one. "
            "For order history, press two. "
            "To return to the main menu, press star."
        ),
        "hold": "Please hold while we connect you to the next available agent.",
        "busy": "All agents are busy. Please stay on the line, or press one to leave a voicemail.",
        "goodbye": "Thank you for calling. Have a great day. Goodbye.",
        "after_hours": (
            "Our hours are Monday through Friday, nine a.m. to six p.m. Eastern. "
            "Please call back during business hours, or press one to leave a message and we will respond promptly."
        ),
    }

    for key, text in menu_prompts.items():
        generate_ivr_prompt(
            text=text,
            voice_id=voice_id,
            output_path=os.path.join(output_dir, f"{key}.wav"),
            language="zh",
        )
        time.sleep(0.3)

    print(f"\nIVR prompts saved to {output_dir}/")


# ---------------------------------------------------------------------------
# Example 2: Dynamic order status message
# ---------------------------------------------------------------------------
def example_dynamic_message():
    print("\n=== Dynamic IVR Messages ===\n")

    voice_id = "YOUR_VOICE_ID"

    # Template-based dynamic messages
    orders = [
        {"id": "20260301001", "status": "shipped", "tracking": "SF1234567890", "eta": "March 15"},
        {"id": "20260228005", "status": "out for delivery", "tracking": "YT9876543210", "eta": "March 12"},
    ]

    os.makedirs("ivr_dynamic", exist_ok=True)
    for i, order in enumerate(orders):
        text = (
            f"Your order {order['id']} is currently {order['status']}. "
            f"Tracking number is {order['tracking']}. "
            f"Estimated delivery is {order['eta']}."
        )
        generate_ivr_prompt(
            text=text,
            voice_id=voice_id,
            output_path=f"ivr_dynamic/order_{i}.wav",
        )
        time.sleep(0.3)


# ---------------------------------------------------------------------------
# Example 3: Multi-language IVR
# ---------------------------------------------------------------------------
def example_multilang_ivr():
    print("\n=== Multi-Language IVR ===\n")

    prompts = {
        "en": {
            "voice_id": "YOUR_EN_VOICE_ID",
            "welcome": "Thank you for calling. For English, stay on the line. For Spanish, press two.",
        },
        "es": {
            "voice_id": "YOUR_ES_VOICE_ID",
            "welcome": "Gracias por llamar. Para espanol, permanezca en la linea. Para ingles, oprima uno.",
        },
    }

    os.makedirs("ivr_multilang", exist_ok=True)
    for lang, config in prompts.items():
        generate_ivr_prompt(
            text=config["welcome"],
            voice_id=config["voice_id"],
            output_path=f"ivr_multilang/welcome_{lang}.wav",
            language=lang,
        )
        time.sleep(0.3)


if __name__ == "__main__":
    example_ivr_menu()
    example_dynamic_message()
    example_multilang_ivr()

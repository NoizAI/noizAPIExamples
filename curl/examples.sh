#!/bin/bash
# =============================================================================
# Noiz.ai TTS API - cURL Examples
#
# Quick reference for testing the API from the command line.
# Replace YOUR_API_KEY and YOUR_VOICE_ID with actual values.
#
# Usage: export NOIZ_API_KEY="your_key" && bash examples.sh
# =============================================================================

API_KEY="${NOIZ_API_KEY:-YOUR_API_KEY}"
BASE_URL="https://noiz.ai/v1"

echo "============================================"
echo "  Noiz.ai API - cURL Examples"
echo "============================================"

# -----------------------------------------------------------------------------
# 1. Text-to-Speech (basic)
# -----------------------------------------------------------------------------
echo ""
echo "--- 1. Basic Text-to-Speech ---"
curl -X POST "$BASE_URL/text-to-speech" \
  -H "Authorization: $API_KEY" \
  -F "text=Hello, welcome to Noiz AI!" \
  -F "voice_id=YOUR_VOICE_ID" \
  -F "output_format=wav" \
  -o output_basic.wav

echo "  Saved: output_basic.wav"

# -----------------------------------------------------------------------------
# 2. TTS with emotion control
# -----------------------------------------------------------------------------
echo ""
echo "--- 2. TTS with Emotion ---"
curl -X POST "$BASE_URL/text-to-speech" \
  -H "Authorization: $API_KEY" \
  -F "text=I am so excited about this new feature!" \
  -F "voice_id=YOUR_VOICE_ID" \
  -F 'emo={"Happiness":0.8,"Surprise":0.5}' \
  -F "output_format=wav" \
  -o output_emotion.wav

echo "  Saved: output_emotion.wav"

# -----------------------------------------------------------------------------
# 3. Spanish TTS with speed control (US localization)
# -----------------------------------------------------------------------------
echo ""
echo "--- 3. Spanish TTS ---"
curl -X POST "$BASE_URL/text-to-speech" \
  -H "Authorization: $API_KEY" \
  -F "text=Hola. Bienvenido a Noiz AI: voz natural para tu producto." \
  -F "voice_id=YOUR_VOICE_ID" \
  -F "target_lang=es" \
  -F "speed=1.1" \
  -F "output_format=mp3" \
  -o output_spanish.mp3

echo "  Saved: output_spanish.mp3"

# -----------------------------------------------------------------------------
# 4. Duration-controlled TTS
# -----------------------------------------------------------------------------
echo ""
echo "--- 4. Duration-Controlled TTS (5 seconds) ---"
curl -X POST "$BASE_URL/text-to-speech" \
  -H "Authorization: $API_KEY" \
  -F "text=This speech will last exactly five seconds." \
  -F "voice_id=YOUR_VOICE_ID" \
  -F "duration=5" \
  -F "trim_silence=true" \
  -o output_duration.wav

echo "  Saved: output_duration.wav"

# -----------------------------------------------------------------------------
# 5. Clone voice from URL
# -----------------------------------------------------------------------------
echo ""
echo "--- 5. Clone Voice from URL ---"
curl -X POST "$BASE_URL/voices" \
  -H "Authorization: $API_KEY" \
  -F "voice_url=https://example.com/sample.wav" \
  -F "display_name=My Cloned Voice" \
  -F "language=en" \
  -F "denoise=true"

# -----------------------------------------------------------------------------
# 6. Clone voice from local file
# -----------------------------------------------------------------------------
echo ""
echo "--- 6. Clone Voice from File ---"
curl -X POST "$BASE_URL/voices" \
  -H "Authorization: $API_KEY" \
  -F "file=@sample_voice.wav" \
  -F "display_name=Local Clone" \
  -F "language=zh" \
  -F "denoise=true"

# -----------------------------------------------------------------------------
# 7. List custom voices
# -----------------------------------------------------------------------------
echo ""
echo "--- 7. List Custom Voices ---"
curl -s "$BASE_URL/voices?voice_type=custom&limit=10" \
  -H "Authorization: $API_KEY" | python3 -m json.tool

# -----------------------------------------------------------------------------
# 8. List built-in voices
# -----------------------------------------------------------------------------
echo ""
echo "--- 8. List Built-in Voices ---"
curl -s "$BASE_URL/voices?voice_type=built-in&limit=5" \
  -H "Authorization: $API_KEY" | python3 -m json.tool

# -----------------------------------------------------------------------------
# 9. Search voices by keyword
# -----------------------------------------------------------------------------
echo ""
echo "--- 9. Search Voices ---"
curl -s "$BASE_URL/voices?voice_type=built-in&keyword=female&limit=5" \
  -H "Authorization: $API_KEY" | python3 -m json.tool

# -----------------------------------------------------------------------------
# 10. Get voice details
# -----------------------------------------------------------------------------
echo ""
echo "--- 10. Get Voice Detail ---"
curl -s "$BASE_URL/voices/YOUR_VOICE_ID" \
  -H "Authorization: $API_KEY" | python3 -m json.tool

# -----------------------------------------------------------------------------
# 11. Delete a voice
# -----------------------------------------------------------------------------
echo ""
echo "--- 11. Delete Voice ---"
curl -X DELETE "$BASE_URL/voices/YOUR_VOICE_ID" \
  -H "Authorization: $API_KEY" | python3 -m json.tool

# -----------------------------------------------------------------------------
# 12. Emotion Enhancement
# -----------------------------------------------------------------------------
echo ""
echo "--- 12. Emotion Enhancement ---"
curl -s -X POST "$BASE_URL/emotion-enhance" \
  -H "Authorization: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"text":"I just received the best news of my life. Everything is going to change."}' \
  | python3 -m json.tool

echo ""
echo "============================================"
echo "  All examples complete!"
echo "============================================"

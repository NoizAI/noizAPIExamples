/**
 * Noiz.ai TTS API - Text-to-Speech (Node.js)
 *
 * Demonstrates:
 *   - Basic TTS with different settings
 *   - Emotion control
 *   - Duration control
 *   - Multi-language support
 */

import fetch from "node-fetch";
import { writeFileSync } from "fs";
import FormData from "form-data";

const BASE_URL = "https://noiz.ai/v1";
const API_KEY = process.env.NOIZ_API_KEY || "YOUR_API_KEY";

async function textToSpeech({
  text,
  voiceId,
  outputPath = "output.wav",
  speed = 1.0,
  outputFormat = "wav",
  targetLang = null,
  emotion = null,
  duration = 0,
  trimSilence = false,
}) {
  const form = new FormData();
  form.append("text", text);
  form.append("voice_id", voiceId);
  form.append("speed", speed.toString());
  form.append("output_format", outputFormat);
  form.append("trim_silence", trimSilence.toString());

  if (targetLang) form.append("target_lang", targetLang);
  if (emotion) form.append("emo", JSON.stringify(emotion));
  if (duration > 0) form.append("duration", duration.toString());

  const resp = await fetch(`${BASE_URL}/text-to-speech`, {
    method: "POST",
    headers: { Authorization: API_KEY },
    body: form,
  });

  if (resp.ok) {
    const buffer = Buffer.from(await resp.arrayBuffer());
    writeFileSync(outputPath, buffer);
    const audioDuration = resp.headers.get("x-audio-duration") || "unknown";
    console.log(`  Saved: ${outputPath} (duration: ${audioDuration}s)`);
    return outputPath;
  }

  console.error(`  Error ${resp.status}: ${await resp.text()}`);
  return null;
}

// ---------------------------------------------------------------------------
// Example 1: Basic English TTS
// ---------------------------------------------------------------------------
async function exampleBasic() {
  console.log("=== Basic TTS ===");
  await textToSpeech({
    text: "Hello! Welcome to Noiz AI, the next generation text-to-speech platform.",
    voiceId: "YOUR_VOICE_ID",
    outputPath: "output_basic.wav",
  });
}

// ---------------------------------------------------------------------------
// Example 2: Spanish TTS with speed control (US localization)
// ---------------------------------------------------------------------------
async function exampleSpanish() {
  console.log("\n=== Spanish TTS with speed ===");
  await textToSpeech({
    text: "Hola. Bienvenido a Noiz AI: voz natural para tu producto.",
    voiceId: "YOUR_VOICE_ID",
    outputPath: "output_spanish.wav",
    speed: 1.1,
    targetLang: "es",
  });
}

// ---------------------------------------------------------------------------
// Example 3: Emotion-controlled TTS
// ---------------------------------------------------------------------------
async function exampleEmotion() {
  console.log("\n=== Emotion TTS ===");
  await textToSpeech({
    text: "I can't believe we did it! This is absolutely amazing!",
    voiceId: "YOUR_VOICE_ID",
    outputPath: "output_emotion.wav",
    emotion: { Happiness: 0.8, Surprise: 0.6 },
  });
}

// ---------------------------------------------------------------------------
// Example 4: Duration-controlled for video dubbing
// ---------------------------------------------------------------------------
async function exampleDuration() {
  console.log("\n=== Duration-Controlled TTS ===");
  await textToSpeech({
    text: "This audio will fit exactly into a five-second video segment.",
    voiceId: "YOUR_VOICE_ID",
    outputPath: "output_duration.wav",
    duration: 5.0,
    trimSilence: true,
  });
}

// Main
(async () => {
  await exampleBasic();
  await exampleSpanish();
  await exampleEmotion();
  await exampleDuration();
})();

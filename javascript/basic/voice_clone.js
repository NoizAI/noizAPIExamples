/**
 * Noiz.ai TTS API - Voice Cloning (Node.js)
 *
 * Demonstrates:
 *   - Clone voice from local file
 *   - Clone voice from remote URL
 *   - Use cloned voice for TTS
 */

import fetch from "node-fetch";
import { createReadStream, writeFileSync } from "fs";
import FormData from "form-data";

const BASE_URL = "https://noiz.ai/v1";
const API_KEY = process.env.NOIZ_API_KEY || "YOUR_API_KEY";

async function cloneFromFile(filePath, displayName, language = "en", denoise = false) {
  const form = new FormData();
  form.append("file", createReadStream(filePath));
  form.append("display_name", displayName);
  form.append("language", language);
  form.append("denoise", denoise.toString());

  const resp = await fetch(`${BASE_URL}/voices`, {
    method: "POST",
    headers: { Authorization: API_KEY },
    body: form,
  });

  if (resp.ok) {
    const result = await resp.json();
    if (result.code === 0) {
      console.log(`  Voice cloned: ${result.data.voice_id} (${result.data.voice_display_name})`);
      return result.data;
    }
  }
  console.error(`  Clone failed: ${resp.status}`);
  return null;
}

async function cloneFromUrl(audioUrl, displayName, language = "en", denoise = true) {
  const form = new FormData();
  form.append("voice_url", audioUrl);
  form.append("display_name", displayName);
  form.append("language", language);
  form.append("denoise", denoise.toString());

  const resp = await fetch(`${BASE_URL}/voices`, {
    method: "POST",
    headers: { Authorization: API_KEY },
    body: form,
  });

  if (resp.ok) {
    const result = await resp.json();
    if (result.code === 0) {
      console.log(`  Voice cloned from URL: ${result.data.voice_id}`);
      return result.data;
    }
  }
  console.error(`  Clone failed: ${resp.status}`);
  return null;
}

async function speakWithVoice(voiceId, text, outputPath) {
  const form = new FormData();
  form.append("text", text);
  form.append("voice_id", voiceId);

  const resp = await fetch(`${BASE_URL}/text-to-speech`, {
    method: "POST",
    headers: { Authorization: API_KEY },
    body: form,
  });

  if (resp.ok) {
    const buffer = Buffer.from(await resp.arrayBuffer());
    writeFileSync(outputPath, buffer);
    console.log(`  Audio saved: ${outputPath}`);
  }
}

// ---------------------------------------------------------------------------
// Example: Clone from URL and generate speech
// ---------------------------------------------------------------------------
(async () => {
  console.log("=== Voice Cloning: From URL ===");
  const result = await cloneFromUrl(
    "https://example.com/sample_voice.wav",
    "Demo Voice",
    "en",
    true
  );

  if (result) {
    console.log("\n=== Using Cloned Voice ===");
    await speakWithVoice(
      result.voice_id,
      "Hello! This is my cloned voice speaking through the Noiz AI API.",
      "cloned_output.wav"
    );
  }
})();

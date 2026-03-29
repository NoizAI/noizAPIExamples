/**
 * Noiz.ai TTS API - Voice Management (Node.js)
 *
 * Demonstrates:
 *   - List custom and built-in voices
 *   - Search voices by keyword
 *   - Get voice details
 *   - Delete a voice
 */

import fetch from "node-fetch";

const BASE_URL = "https://noiz.ai/v1";
const API_KEY = process.env.NOIZ_API_KEY || "YOUR_API_KEY";
const HEADERS = { Authorization: API_KEY };

async function listVoices(voiceType = "custom", { keyword, skip = 0, limit = 10 } = {}) {
  const params = new URLSearchParams({
    voice_type: voiceType,
    skip: skip.toString(),
    limit: limit.toString(),
  });
  if (keyword) params.set("keyword", keyword);

  const resp = await fetch(`${BASE_URL}/voices?${params}`, { headers: HEADERS });

  if (resp.ok) {
    const result = await resp.json();
    const { total_count, voices } = result.data;
    console.log(`  Total: ${total_count} (showing ${voices.length})`);
    voices.forEach((v) => {
      console.log(`    [${v.voice_id}] ${v.display_name} (${v.voice_type})`);
    });
    return voices;
  }
  console.error(`  Error: ${resp.status}`);
  return [];
}

async function getVoice(voiceId) {
  const resp = await fetch(`${BASE_URL}/voices/${voiceId}`, { headers: HEADERS });
  if (resp.ok) {
    const result = await resp.json();
    console.log("  Voice:", JSON.stringify(result.data, null, 2));
    return result.data;
  }
  console.error(`  Error: ${resp.status}`);
  return null;
}

async function deleteVoice(voiceId) {
  const resp = await fetch(`${BASE_URL}/voices/${voiceId}`, {
    method: "DELETE",
    headers: HEADERS,
  });
  if (resp.ok) {
    const result = await resp.json();
    console.log(`  Deleted: ${result.data.display_name}`);
    return true;
  }
  console.error(`  Error: ${resp.status}`);
  return false;
}

// Main
(async () => {
  console.log("=== Custom Voices ===");
  await listVoices("custom");

  console.log("\n=== Built-in Voices ===");
  await listVoices("built-in", { limit: 5 });

  console.log("\n=== Search Voices ===");
  await listVoices("built-in", { keyword: "female" });

  console.log("\n=== Voice Detail ===");
  await getVoice("YOUR_VOICE_ID");
})();

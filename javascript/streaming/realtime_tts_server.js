/**
 * Noiz.ai TTS API - Real-time TTS HTTP Server (Node.js)
 *
 * Use Case: Provides a local HTTP endpoint that converts text to speech
 * on-the-fly, suitable for:
 *   - Web applications needing server-side TTS
 *   - Chat applications with voice output
 *   - Kiosk / signage systems
 *   - Voice-enabled web services
 *
 * Start:  node streaming/realtime_tts_server.js
 * Usage:  GET http://localhost:3100/tts?text=Hello&voice_id=xxx
 */

import http from "http";
import fetch from "node-fetch";
import FormData from "form-data";

const BASE_URL = "https://noiz.ai/v1";
const API_KEY = process.env.NOIZ_API_KEY || "YOUR_API_KEY";
const PORT = 3100;

async function handleTTS(req, res) {
  const url = new URL(req.url, `http://localhost:${PORT}`);

  if (url.pathname !== "/tts") {
    res.writeHead(404, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ error: "Not found. Use GET /tts?text=...&voice_id=..." }));
    return;
  }

  const text = url.searchParams.get("text");
  const voiceId = url.searchParams.get("voice_id") || "YOUR_DEFAULT_VOICE_ID";
  const format = url.searchParams.get("format") || "wav";
  const speed = parseFloat(url.searchParams.get("speed") || "1.0");
  const lang = url.searchParams.get("lang");
  const emo = url.searchParams.get("emo");

  if (!text) {
    res.writeHead(400, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ error: "Missing 'text' parameter" }));
    return;
  }

  try {
    const form = new FormData();
    form.append("text", text);
    form.append("voice_id", voiceId);
    form.append("speed", speed.toString());
    form.append("output_format", format);
    form.append("trim_silence", "true");
    if (lang) form.append("target_lang", lang);
    if (emo) form.append("emo", emo);

    const apiResp = await fetch(`${BASE_URL}/text-to-speech`, {
      method: "POST",
      headers: { Authorization: API_KEY },
      body: form,
    });

    if (!apiResp.ok) {
      const errText = await apiResp.text();
      res.writeHead(apiResp.status, { "Content-Type": "application/json" });
      res.end(JSON.stringify({ error: errText }));
      return;
    }

    const contentType = format === "mp3" ? "audio/mpeg" : "audio/wav";
    const audioDuration = apiResp.headers.get("x-audio-duration");

    res.writeHead(200, {
      "Content-Type": contentType,
      "X-Audio-Duration": audioDuration || "",
      "Access-Control-Allow-Origin": "*",
    });

    const buffer = Buffer.from(await apiResp.arrayBuffer());
    res.end(buffer);
  } catch (err) {
    res.writeHead(500, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ error: err.message }));
  }
}

const server = http.createServer(handleTTS);
server.listen(PORT, () => {
  console.log(`Noiz TTS Server running at http://localhost:${PORT}`);
  console.log(`\nUsage examples:`);
  console.log(`  GET /tts?text=Hello&voice_id=YOUR_VOICE_ID`);
  console.log(`  GET /tts?text=Hello&voice_id=YOUR_VOICE_ID&lang=en`);
  console.log(`  GET /tts?text=Wow!&voice_id=YOUR_VOICE_ID&emo={"Surprise":0.8}`);
  console.log(`  GET /tts?text=Hello&voice_id=YOUR_VOICE_ID&format=mp3&speed=1.2`);
});

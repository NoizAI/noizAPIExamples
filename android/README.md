# Android (Kotlin) — Noiz.ai TTS Demo

This folder contains a sample Android project that shows how to call the Noiz.ai TTS API from Kotlin.

## Project layout

```
NoizTTSDemo/
├── app/src/main/java/ai/noiz/ttsdemo/
│   ├── NoizTTSClient.kt       # Reusable API client
│   ├── MainActivity.kt         # Demo UI
│   └── RobotVoiceService.kt    # Robot / kiosk voice layer
├── app/src/main/res/layout/
│   └── activity_main.xml
└── app/build.gradle.kts
```

## Components

### `NoizTTSClient`

A thin HTTP client for:

- `textToSpeech()` — text-to-speech
- `cloneVoiceFromFile()` / `cloneVoiceFromUrl()` — voice cloning
- `listVoices()` — list voices
- `enhanceEmotion()` — emotion enhancement

### `RobotVoiceService`

Built for robotics and kiosk deployments:

- **Disk cache** — cache frequent phrases for faster playback
- **Queue** — play multiple sentences in order
- **Preload** — warm the cache at startup
- **Emotion** — optional emotion maps per utterance

## Run the demo

1. Open `NoizTTSDemo/` in Android Studio.
2. Add your key to `local.properties`:

   ```
   noiz.api.key=your_api_key_here
   ```

3. Replace `YOUR_VOICE_ID` in `MainActivity.kt` with a real voice ID from the API.
4. Build and run.

## Drop into your app

Copy `NoizTTSClient.kt` and add dependencies:

```kotlin
implementation("com.squareup.okhttp3:okhttp:4.12.0")
implementation("com.google.code.gson:gson:2.10.1")
implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.7.3")
```

Example:

```kotlin
val client = NoizTTSClient("YOUR_API_KEY")

// Inside a coroutine
val result = client.textToSpeech(
    text = "Hello, world!",
    voiceId = "your_voice_id",
    trimSilence = true,
)
// result.audioData is WAV bytes
```

## Robotics integration

```kotlin
val robotVoice = RobotVoiceService(
    context = this,
    apiKey = "YOUR_API_KEY",
    defaultVoiceId = "your_voice_id",
    defaultLanguage = "en",
)

robotVoice.preloadPhrases(listOf(
    "Welcome! How can I help you today?",
    "One moment please.",
    "Your order is ready at the counter.",
))

robotVoice.speak("Welcome! How can I help you today?")

robotVoice.speak(
    text = "Great news — your issue is resolved.",
    emotion = mapOf("Happiness" to 0.7f),
)
```

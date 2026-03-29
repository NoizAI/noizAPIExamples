package ai.noiz.ttsdemo

import android.content.Context
import android.media.AudioAttributes
import android.media.MediaPlayer
import android.util.Log
import kotlinx.coroutines.*
import java.io.File
import java.io.FileOutputStream
import java.security.MessageDigest

/**
 * Android service layer for robot / kiosk / smart device integration.
 *
 * Designed for:
 *   - Service robots (reception, hospitality, retail)
 *   - Educational robots
 *   - Smart kiosks and information terminals
 *   - Companion devices
 *
 * Features:
 *   - Local caching of frequently used phrases
 *   - Emotion-aware speech
 *   - Queue-based sequential playback
 *   - Multi-language support
 */
class RobotVoiceService(
    private val context: Context,
    apiKey: String,
    private val defaultVoiceId: String,
    private val defaultLanguage: String = "zh",
) {
    private val client = NoizTTSClient(apiKey)
    private val scope = CoroutineScope(Dispatchers.Main + SupervisorJob())
    private var mediaPlayer: MediaPlayer? = null
    private val cacheDir = File(context.cacheDir, "tts_cache").also { it.mkdirs() }
    private val playbackQueue = ArrayDeque<SpeechRequest>()
    private var isPlaying = false

    data class SpeechRequest(
        val text: String,
        val voiceId: String? = null,
        val emotion: Map<String, Float>? = null,
        val speed: Float = 1.0f,
        val language: String? = null,
        val onComplete: (() -> Unit)? = null,
    )

    /**
     * Speak text immediately (skips queue).
     */
    fun speak(
        text: String,
        emotion: Map<String, Float>? = null,
        speed: Float = 1.0f,
        onComplete: (() -> Unit)? = null,
    ) {
        scope.launch {
            val audio = generateOrCache(text, defaultVoiceId, emotion, speed)
            if (audio != null) {
                playAudio(audio, onComplete)
            }
        }
    }

    /**
     * Add speech to queue for sequential playback (for multi-sentence responses).
     */
    fun enqueue(request: SpeechRequest) {
        playbackQueue.addLast(request)
        if (!isPlaying) processQueue()
    }

    /**
     * Pre-cache common phrases for instant playback.
     * Call during device boot or idle time.
     */
    fun preloadPhrases(phrases: List<String>) {
        scope.launch(Dispatchers.IO) {
            phrases.forEach { phrase ->
                try {
                    generateOrCache(phrase, defaultVoiceId)
                    Log.d("RobotVoice", "Cached: ${phrase.take(30)}...")
                } catch (e: Exception) {
                    Log.e("RobotVoice", "Cache failed: ${phrase.take(30)}", e)
                }
            }
        }
    }

    fun stop() {
        mediaPlayer?.stop()
        playbackQueue.clear()
        isPlaying = false
    }

    fun release() {
        stop()
        scope.cancel()
        mediaPlayer?.release()
    }

    // -----------------------------------------------------------------------
    // Internal
    // -----------------------------------------------------------------------

    private suspend fun generateOrCache(
        text: String,
        voiceId: String,
        emotion: Map<String, Float>? = null,
        speed: Float = 1.0f,
    ): ByteArray? {
        val cacheKey = md5("$text|$voiceId|$emotion|$speed")
        val cacheFile = File(cacheDir, "$cacheKey.wav")

        if (cacheFile.exists()) {
            return cacheFile.readBytes()
        }

        return try {
            val result = client.textToSpeech(
                text = text,
                voiceId = voiceId,
                speed = speed,
                emotion = emotion,
                targetLang = defaultLanguage,
                trimSilence = true,
            )
            withContext(Dispatchers.IO) {
                cacheFile.writeBytes(result.audioData)
            }
            result.audioData
        } catch (e: Exception) {
            Log.e("RobotVoice", "TTS error", e)
            null
        }
    }

    private fun playAudio(audioData: ByteArray, onComplete: (() -> Unit)? = null) {
        mediaPlayer?.release()

        val tempFile = File(context.cacheDir, "robot_tts_current.wav")
        FileOutputStream(tempFile).use { it.write(audioData) }

        mediaPlayer = MediaPlayer().apply {
            setAudioAttributes(
                AudioAttributes.Builder()
                    .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                    .setUsage(AudioAttributes.USAGE_ASSISTANT)
                    .build()
            )
            setDataSource(tempFile.absolutePath)
            prepare()
            start()
            setOnCompletionListener {
                isPlaying = false
                onComplete?.invoke()
                processQueue()
            }
        }
        isPlaying = true
    }

    private fun processQueue() {
        val next = playbackQueue.removeFirstOrNull() ?: return

        scope.launch {
            val audio = generateOrCache(
                text = next.text,
                voiceId = next.voiceId ?: defaultVoiceId,
                emotion = next.emotion,
                speed = next.speed,
            )
            if (audio != null) {
                playAudio(audio, next.onComplete)
            } else {
                processQueue()
            }
        }
    }

    private fun md5(input: String): String {
        val digest = MessageDigest.getInstance("MD5")
        return digest.digest(input.toByteArray())
            .joinToString("") { "%02x".format(it) }
    }
}

package ai.noiz.ttsdemo

import android.media.AudioAttributes
import android.media.MediaPlayer
import android.os.Bundle
import android.util.Log
import android.widget.Button
import android.widget.EditText
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import kotlinx.coroutines.*
import java.io.File
import java.io.FileOutputStream

/**
 * Demo Activity showcasing Noiz.ai TTS on Android.
 *
 * Features:
 *   - Text input with TTS playback
 *   - Voice selection (built-in & custom)
 *   - Emotion enhancement toggle
 *   - Audio playback via MediaPlayer
 */
class MainActivity : AppCompatActivity() {

    private lateinit var client: NoizTTSClient
    private var mediaPlayer: MediaPlayer? = null
    private val scope = CoroutineScope(Dispatchers.Main + SupervisorJob())

    private lateinit var editText: EditText
    private lateinit var btnSpeak: Button
    private lateinit var btnClone: Button
    private lateinit var btnEmotion: Button
    private lateinit var tvStatus: TextView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        client = NoizTTSClient(BuildConfig.NOIZ_API_KEY)

        editText = findViewById(R.id.editText)
        btnSpeak = findViewById(R.id.btnSpeak)
        btnClone = findViewById(R.id.btnClone)
        btnEmotion = findViewById(R.id.btnEmotion)
        tvStatus = findViewById(R.id.tvStatus)

        btnSpeak.setOnClickListener { speakText() }
        btnClone.setOnClickListener { listVoices() }
        btnEmotion.setOnClickListener { enhanceAndSpeak() }
    }

    /**
     * Basic TTS: convert text and play audio.
     */
    private fun speakText() {
        val text = editText.text.toString().trim()
        if (text.isEmpty()) {
            Toast.makeText(this, "Please enter text", Toast.LENGTH_SHORT).show()
            return
        }

        tvStatus.text = "Generating speech..."
        btnSpeak.isEnabled = false

        scope.launch {
            try {
                val result = client.textToSpeech(
                    text = text,
                    voiceId = "YOUR_VOICE_ID",  // Replace with actual voice ID
                    speed = 1.0f,
                    outputFormat = "wav",
                    trimSilence = true,
                )
                playAudio(result.audioData, result.format)
                tvStatus.text = "Playing (${result.audioDuration}s)"
            } catch (e: Exception) {
                Log.e("NoizTTS", "TTS failed", e)
                tvStatus.text = "Error: ${e.message}"
            } finally {
                btnSpeak.isEnabled = true
            }
        }
    }

    /**
     * Emotion-enhanced TTS: auto-annotate text then speak.
     */
    private fun enhanceAndSpeak() {
        val text = editText.text.toString().trim()
        if (text.isEmpty()) return

        tvStatus.text = "Enhancing emotion..."

        scope.launch {
            try {
                val enhanced = client.enhanceEmotion(text)
                tvStatus.text = "Enhanced: $enhanced\nGenerating..."

                val result = client.textToSpeech(
                    text = enhanced,
                    voiceId = "YOUR_VOICE_ID",
                    trimSilence = true,
                )
                playAudio(result.audioData, result.format)
                tvStatus.text = "Playing emotion-enhanced audio (${result.audioDuration}s)"
            } catch (e: Exception) {
                tvStatus.text = "Error: ${e.message}"
            }
        }
    }

    /**
     * List available voices and display them.
     */
    private fun listVoices() {
        tvStatus.text = "Loading voices..."

        scope.launch {
            try {
                val voices = client.listVoices(voiceType = "built-in", limit = 5)
                val voiceList = voices.joinToString("\n") {
                    "• ${it.displayName} (${it.voiceId})"
                }
                tvStatus.text = "Available voices:\n$voiceList"
            } catch (e: Exception) {
                tvStatus.text = "Error: ${e.message}"
            }
        }
    }

    /**
     * Play audio bytes through MediaPlayer.
     */
    private fun playAudio(audioData: ByteArray, format: String) {
        mediaPlayer?.release()

        val tempFile = File(cacheDir, "tts_output.$format")
        FileOutputStream(tempFile).use { it.write(audioData) }

        mediaPlayer = MediaPlayer().apply {
            setAudioAttributes(
                AudioAttributes.Builder()
                    .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                    .setUsage(AudioAttributes.USAGE_MEDIA)
                    .build()
            )
            setDataSource(tempFile.absolutePath)
            prepare()
            start()
            setOnCompletionListener {
                tvStatus.text = "Playback complete"
            }
        }
    }

    override fun onDestroy() {
        super.onDestroy()
        scope.cancel()
        mediaPlayer?.release()
    }
}

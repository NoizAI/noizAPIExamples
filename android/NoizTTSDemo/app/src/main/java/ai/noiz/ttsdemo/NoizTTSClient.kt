package ai.noiz.ttsdemo

import com.google.gson.Gson
import com.google.gson.annotations.SerializedName
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.MultipartBody
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.asRequestBody
import okhttp3.RequestBody.Companion.toRequestBody
import java.io.File
import java.io.IOException
import java.util.concurrent.TimeUnit

/**
 * Noiz.ai TTS API client for Android.
 *
 * Usage:
 *   val client = NoizTTSClient("YOUR_API_KEY")
 *   val audioBytes = client.textToSpeech("Hello world", voiceId = "xxx")
 */
class NoizTTSClient(private val apiKey: String) {

    companion object {
        private const val BASE_URL = "https://noiz.ai/v1"
    }

    private val httpClient = OkHttpClient.Builder()
        .connectTimeout(30, TimeUnit.SECONDS)
        .readTimeout(60, TimeUnit.SECONDS)
        .writeTimeout(30, TimeUnit.SECONDS)
        .build()

    private val gson = Gson()

    // -----------------------------------------------------------------------
    // Text-to-Speech
    // -----------------------------------------------------------------------

    /**
     * Convert text to speech. Returns raw audio bytes (WAV or MP3).
     */
    suspend fun textToSpeech(
        text: String,
        voiceId: String,
        speed: Float = 1.0f,
        outputFormat: String = "wav",
        targetLang: String? = null,
        emotion: Map<String, Float>? = null,
        duration: Float = 0f,
        trimSilence: Boolean = false,
        similarityEnh: Boolean = false,
    ): TTSResult = withContext(Dispatchers.IO) {
        val bodyBuilder = MultipartBody.Builder()
            .setType(MultipartBody.FORM)
            .addFormDataPart("text", text)
            .addFormDataPart("voice_id", voiceId)
            .addFormDataPart("speed", speed.toString())
            .addFormDataPart("output_format", outputFormat)
            .addFormDataPart("trim_silence", trimSilence.toString())
            .addFormDataPart("similarity_enh", similarityEnh.toString())

        targetLang?.let { bodyBuilder.addFormDataPart("target_lang", it) }
        emotion?.let { bodyBuilder.addFormDataPart("emo", gson.toJson(it)) }
        if (duration > 0f) bodyBuilder.addFormDataPart("duration", duration.toString())

        val request = Request.Builder()
            .url("$BASE_URL/text-to-speech")
            .header("Authorization", apiKey)
            .post(bodyBuilder.build())
            .build()

        val response = httpClient.newCall(request).execute()
        if (!response.isSuccessful) {
            throw IOException("TTS failed: ${response.code} - ${response.body?.string()}")
        }

        TTSResult(
            audioData = response.body!!.bytes(),
            audioDuration = response.header("X-Audio-Duration")?.toFloatOrNull() ?: 0f,
            format = outputFormat,
        )
    }

    // -----------------------------------------------------------------------
    // Voice Cloning
    // -----------------------------------------------------------------------

    /**
     * Clone a voice from a local audio file.
     */
    suspend fun cloneVoiceFromFile(
        audioFile: File,
        displayName: String,
        language: String = "en",
        denoise: Boolean = false,
    ): CloneResult = withContext(Dispatchers.IO) {
        val mediaType = "audio/*".toMediaType()
        val body = MultipartBody.Builder()
            .setType(MultipartBody.FORM)
            .addFormDataPart("file", audioFile.name, audioFile.asRequestBody(mediaType))
            .addFormDataPart("display_name", displayName)
            .addFormDataPart("language", language)
            .addFormDataPart("denoise", denoise.toString())
            .build()

        val request = Request.Builder()
            .url("$BASE_URL/voices")
            .header("Authorization", apiKey)
            .post(body)
            .build()

        val response = httpClient.newCall(request).execute()
        val json = response.body?.string() ?: throw IOException("Empty response")
        val apiResp = gson.fromJson(json, ApiResponse::class.java)
        if (apiResp.code != 0) throw IOException("Clone failed: ${apiResp.message}")

        CloneResult(
            voiceId = apiResp.data?.voiceId ?: "",
            displayName = apiResp.data?.voiceDisplayName ?: displayName,
        )
    }

    /**
     * Clone a voice from a remote audio URL.
     */
    suspend fun cloneVoiceFromUrl(
        audioUrl: String,
        displayName: String,
        language: String = "en",
        denoise: Boolean = true,
    ): CloneResult = withContext(Dispatchers.IO) {
        val body = MultipartBody.Builder()
            .setType(MultipartBody.FORM)
            .addFormDataPart("voice_url", audioUrl)
            .addFormDataPart("display_name", displayName)
            .addFormDataPart("language", language)
            .addFormDataPart("denoise", denoise.toString())
            .build()

        val request = Request.Builder()
            .url("$BASE_URL/voices")
            .header("Authorization", apiKey)
            .post(body)
            .build()

        val response = httpClient.newCall(request).execute()
        val json = response.body?.string() ?: throw IOException("Empty response")
        val apiResp = gson.fromJson(json, ApiResponse::class.java)
        if (apiResp.code != 0) throw IOException("Clone failed: ${apiResp.message}")

        CloneResult(
            voiceId = apiResp.data?.voiceId ?: "",
            displayName = apiResp.data?.voiceDisplayName ?: displayName,
        )
    }

    // -----------------------------------------------------------------------
    // Voice Management
    // -----------------------------------------------------------------------

    /**
     * List voices (custom or built-in).
     */
    suspend fun listVoices(
        voiceType: String = "custom",
        keyword: String? = null,
        skip: Int = 0,
        limit: Int = 10,
    ): List<Voice> = withContext(Dispatchers.IO) {
        val urlBuilder = StringBuilder("$BASE_URL/voices?voice_type=$voiceType&skip=$skip&limit=$limit")
        keyword?.let { urlBuilder.append("&keyword=$it") }

        val request = Request.Builder()
            .url(urlBuilder.toString())
            .header("Authorization", apiKey)
            .get()
            .build()

        val response = httpClient.newCall(request).execute()
        val json = response.body?.string() ?: return@withContext emptyList()
        val result = gson.fromJson(json, VoiceListResponse::class.java)
        result.data?.voices ?: emptyList()
    }

    /**
     * Enhance text with emotion annotations.
     */
    suspend fun enhanceEmotion(text: String): String = withContext(Dispatchers.IO) {
        val jsonBody = gson.toJson(mapOf("text" to text))
        val body = jsonBody.toRequestBody("application/json".toMediaType())

        val request = Request.Builder()
            .url("$BASE_URL/emotion-enhance")
            .header("Authorization", apiKey)
            .post(body)
            .build()

        val response = httpClient.newCall(request).execute()
        val respJson = response.body?.string() ?: return@withContext text
        val result = gson.fromJson(respJson, EmotionResponse::class.java)
        result.data?.emotionEnhance ?: text
    }

    // -----------------------------------------------------------------------
    // Data classes
    // -----------------------------------------------------------------------

    data class TTSResult(
        val audioData: ByteArray,
        val audioDuration: Float,
        val format: String,
    )

    data class CloneResult(
        val voiceId: String,
        val displayName: String,
    )

    data class Voice(
        @SerializedName("voice_id") val voiceId: String = "",
        @SerializedName("display_name") val displayName: String = "",
        @SerializedName("voice_type") val voiceType: String = "",
        val labels: String = "",
        val sample: String? = null,
    )

    // Internal response wrappers
    private data class ApiResponse(
        val code: Int = -1,
        val message: String = "",
        val data: ApiData? = null,
    )

    private data class ApiData(
        @SerializedName("voice_id") val voiceId: String? = null,
        @SerializedName("voice_display_name") val voiceDisplayName: String? = null,
    )

    private data class VoiceListResponse(
        val code: Int = -1,
        val data: VoiceListData? = null,
    )

    private data class VoiceListData(
        @SerializedName("total_count") val totalCount: Int = 0,
        val voices: List<Voice> = emptyList(),
    )

    private data class EmotionResponse(
        val code: Int = -1,
        val data: EmotionData? = null,
    )

    private data class EmotionData(
        @SerializedName("emotion_enhance") val emotionEnhance: String? = null,
    )
}

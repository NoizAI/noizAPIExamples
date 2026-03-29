using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;

/// <summary>
/// Noiz.ai TTS Manager for Unity.
///
/// Use Cases:
///   - Game NPC dialogue generation
///   - Dynamic narration and cutscene voiceovers
///   - In-game announcements
///   - Character voice preview in editors
///
/// Usage:
///   1. Attach this script to a GameObject
///   2. Set apiKey and defaultVoiceId in the Inspector
///   3. Call Speak() or SpeakWithEmotion() from your game scripts
/// </summary>
public class NoizTTSManager : MonoBehaviour
{
    [Header("API Configuration")]
    [SerializeField] private string apiKey = "YOUR_API_KEY";
    [SerializeField] private string defaultVoiceId = "YOUR_VOICE_ID";

    [Header("Audio Settings")]
    [SerializeField] private string defaultLanguage = "en";
    [SerializeField] private float defaultSpeed = 1.0f;
    [SerializeField] private bool trimSilence = true;

    [Header("Cache")]
    [SerializeField] private bool enableCache = true;

    private const string BASE_URL = "https://noiz.ai/v1";
    private AudioSource audioSource;
    private Dictionary<string, AudioClip> audioCache = new Dictionary<string, AudioClip>();

    private void Awake()
    {
        audioSource = GetComponent<AudioSource>();
        if (audioSource == null)
            audioSource = gameObject.AddComponent<AudioSource>();
    }

    // -----------------------------------------------------------------------
    // Public API
    // -----------------------------------------------------------------------

    /// <summary>
    /// Speak text using the default voice.
    /// </summary>
    public void Speak(string text, Action onComplete = null)
    {
        StartCoroutine(SpeakCoroutine(text, defaultVoiceId, null, defaultSpeed, onComplete));
    }

    /// <summary>
    /// Speak text with a specific voice and emotion.
    /// </summary>
    public void SpeakWithEmotion(
        string text,
        string voiceId,
        Dictionary<string, float> emotion,
        float speed = 1.0f,
        Action onComplete = null)
    {
        StartCoroutine(SpeakCoroutine(text, voiceId, emotion, speed, onComplete));
    }

    /// <summary>
    /// Speak NPC dialogue (convenience for game scripts).
    /// </summary>
    public void SpeakNPC(NPCDialogue dialogue, Action onComplete = null)
    {
        StartCoroutine(SpeakCoroutine(
            dialogue.text,
            dialogue.voiceId,
            dialogue.emotion,
            dialogue.speed,
            onComplete));
    }

    /// <summary>
    /// Pre-cache a set of dialogue lines (call during loading screen).
    /// </summary>
    public void PreloadDialogues(NPCDialogue[] dialogues, Action onAllLoaded = null)
    {
        StartCoroutine(PreloadCoroutine(dialogues, onAllLoaded));
    }

    public bool IsPlaying => audioSource != null && audioSource.isPlaying;

    // -----------------------------------------------------------------------
    // Coroutines
    // -----------------------------------------------------------------------

    private IEnumerator SpeakCoroutine(
        string text,
        string voiceId,
        Dictionary<string, float> emotion,
        float speed,
        Action onComplete)
    {
        string cacheKey = GetCacheKey(text, voiceId, emotion, speed);

        if (enableCache && audioCache.TryGetValue(cacheKey, out AudioClip cached))
        {
            PlayClip(cached, onComplete);
            yield break;
        }

        WWWForm form = new WWWForm();
        form.AddField("text", text);
        form.AddField("voice_id", voiceId ?? defaultVoiceId);
        form.AddField("speed", speed.ToString("F2"));
        form.AddField("output_format", "wav");
        form.AddField("target_lang", defaultLanguage);
        form.AddField("trim_silence", trimSilence.ToString().ToLower());

        if (emotion != null && emotion.Count > 0)
        {
            string emoJson = DictToJson(emotion);
            form.AddField("emo", emoJson);
        }

        using (UnityWebRequest req = UnityWebRequest.Post($"{BASE_URL}/text-to-speech", form))
        {
            req.SetRequestHeader("Authorization", apiKey);
            req.downloadHandler = new DownloadHandlerBuffer();

            yield return req.SendWebRequest();

            if (req.result == UnityWebRequest.Result.Success)
            {
                byte[] audioData = req.downloadHandler.data;
                AudioClip clip = WavToAudioClip(audioData, text);

                if (clip != null)
                {
                    if (enableCache)
                        audioCache[cacheKey] = clip;

                    PlayClip(clip, onComplete);
                }
                else
                {
                    Debug.LogError("[NoizTTS] Failed to parse audio");
                    onComplete?.Invoke();
                }
            }
            else
            {
                Debug.LogError($"[NoizTTS] API error: {req.responseCode} - {req.downloadHandler.text}");
                onComplete?.Invoke();
            }
        }
    }

    private IEnumerator PreloadCoroutine(NPCDialogue[] dialogues, Action onAllLoaded)
    {
        int loaded = 0;
        foreach (var d in dialogues)
        {
            yield return SpeakCoroutine(d.text, d.voiceId, d.emotion, d.speed, () => loaded++);
            audioSource.Stop();
        }
        Debug.Log($"[NoizTTS] Preloaded {loaded}/{dialogues.Length} dialogues");
        onAllLoaded?.Invoke();
    }

    // -----------------------------------------------------------------------
    // Audio Helpers
    // -----------------------------------------------------------------------

    private void PlayClip(AudioClip clip, Action onComplete)
    {
        audioSource.clip = clip;
        audioSource.Play();

        if (onComplete != null)
            StartCoroutine(WaitForPlayback(clip.length, onComplete));
    }

    private IEnumerator WaitForPlayback(float duration, Action onComplete)
    {
        yield return new WaitForSeconds(duration);
        onComplete?.Invoke();
    }

    /// <summary>
    /// Parse WAV byte data into an AudioClip.
    /// Supports 16-bit PCM WAV format.
    /// </summary>
    private AudioClip WavToAudioClip(byte[] wavData, string clipName)
    {
        if (wavData.Length < 44) return null;

        int channels = BitConverter.ToInt16(wavData, 22);
        int sampleRate = BitConverter.ToInt32(wavData, 24);
        int bitsPerSample = BitConverter.ToInt16(wavData, 34);
        int dataStart = 44;
        int dataSize = wavData.Length - dataStart;

        if (bitsPerSample != 16)
        {
            Debug.LogWarning($"[NoizTTS] Unsupported bits per sample: {bitsPerSample}");
            return null;
        }

        int sampleCount = dataSize / 2;
        float[] samples = new float[sampleCount];

        for (int i = 0; i < sampleCount; i++)
        {
            short raw = BitConverter.ToInt16(wavData, dataStart + i * 2);
            samples[i] = raw / 32768f;
        }

        AudioClip clip = AudioClip.Create(clipName, sampleCount / channels, channels, sampleRate, false);
        clip.SetData(samples, 0);
        return clip;
    }

    // -----------------------------------------------------------------------
    // Utility
    // -----------------------------------------------------------------------

    private string GetCacheKey(string text, string voiceId, Dictionary<string, float> emotion, float speed)
    {
        string emoStr = emotion != null ? DictToJson(emotion) : "";
        return $"{text}|{voiceId}|{emoStr}|{speed:F2}".GetHashCode().ToString("X");
    }

    private string DictToJson(Dictionary<string, float> dict)
    {
        StringBuilder sb = new StringBuilder("{");
        bool first = true;
        foreach (var kv in dict)
        {
            if (!first) sb.Append(",");
            sb.Append($"\"{kv.Key}\":{kv.Value:F1}");
            first = false;
        }
        sb.Append("}");
        return sb.ToString();
    }

    // -----------------------------------------------------------------------
    // Data Types
    // -----------------------------------------------------------------------

    [Serializable]
    public class NPCDialogue
    {
        public string text;
        public string voiceId;
        public float speed = 1.0f;
        [NonSerialized] public Dictionary<string, float> emotion;

        public NPCDialogue(string text, string voiceId, Dictionary<string, float> emotion = null, float speed = 1.0f)
        {
            this.text = text;
            this.voiceId = voiceId;
            this.emotion = emotion;
            this.speed = speed;
        }
    }
}

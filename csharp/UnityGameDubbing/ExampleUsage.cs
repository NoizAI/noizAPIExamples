using System.Collections;
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// Example: How to use NoizTTSManager in a Unity game.
///
/// Attach this to a GameObject alongside NoizTTSManager.
/// </summary>
public class ExampleUsage : MonoBehaviour
{
    private NoizTTSManager tts;

    private void Start()
    {
        tts = GetComponent<NoizTTSManager>();

        // --- Example 1: Simple NPC greeting ---
        tts.Speak("Welcome, brave adventurer! The kingdom needs your help.");

        // --- Example 2: Preload common dialogues during loading ---
        StartCoroutine(PreloadAndPlay());
    }

    private IEnumerator PreloadAndPlay()
    {
        var dialogues = new NoizTTSManager.NPCDialogue[]
        {
            // Quest giver
            new NoizTTSManager.NPCDialogue(
                text: "A dark shadow has fallen over our village. Will you help us?",
                voiceId: "ELDER_VOICE_ID",
                emotion: new Dictionary<string, float> { { "Sadness", 0.5f }, { "Fear", 0.3f } }
            ),
            // Excited merchant
            new NoizTTSManager.NPCDialogue(
                text: "Hey there! I've got the finest potions in all the land! Take a look!",
                voiceId: "MERCHANT_VOICE_ID",
                emotion: new Dictionary<string, float> { { "Happiness", 0.7f } },
                speed: 1.1f
            ),
            // Angry villain
            new NoizTTSManager.NPCDialogue(
                text: "You dare challenge me? You will regret this!",
                voiceId: "VILLAIN_VOICE_ID",
                emotion: new Dictionary<string, float> { { "Anger", 0.8f } }
            ),
            // Combat bark
            new NoizTTSManager.NPCDialogue(
                text: "For honor and glory!",
                voiceId: "KNIGHT_VOICE_ID",
                emotion: new Dictionary<string, float> { { "Anger", 0.6f } },
                speed: 1.2f
            ),
        };

        bool loaded = false;
        tts.PreloadDialogues(dialogues, () => loaded = true);

        yield return new WaitUntil(() => loaded);
        Debug.Log("All dialogues preloaded!");

        // Play a quest dialogue sequence
        yield return PlayDialogueSequence(dialogues);
    }

    private IEnumerator PlayDialogueSequence(NoizTTSManager.NPCDialogue[] dialogues)
    {
        foreach (var dialogue in dialogues)
        {
            bool done = false;
            tts.SpeakNPC(dialogue, () => done = true);

            yield return new WaitUntil(() => done);
            yield return new WaitForSeconds(0.5f);
        }

        Debug.Log("Dialogue sequence complete!");
    }

    // -----------------------------------------------------------------------
    // Example 3: Fantasy RPG (mentor and apprentice)
    // -----------------------------------------------------------------------
    public void PlayFantasyMentorDialogue()
    {
        var masterDialogue = new NoizTTSManager.NPCDialogue(
            text: "The path ahead is long and steep. Are you certain you are ready?",
            voiceId: "MASTER_VOICE_ID",
            emotion: new Dictionary<string, float> { { "Sadness", 0.2f } }
        );

        var discipleDialogue = new NoizTTSManager.NPCDialogue(
            text: "Master, I am certain. I will follow you and learn everything you can teach.",
            voiceId: "DISCIPLE_VOICE_ID",
            emotion: new Dictionary<string, float> { { "Happiness", 0.4f } }
        );

        tts.SpeakNPC(masterDialogue, () =>
        {
            tts.SpeakNPC(discipleDialogue);
        });
    }

    // -----------------------------------------------------------------------
    // Example 4: Dynamic announcement
    // -----------------------------------------------------------------------
    public void AnnounceEvent(string eventName)
    {
        tts.SpeakWithEmotion(
            $"Attention! A {eventName} event has begun! All players report to the main hall!",
            "ANNOUNCER_VOICE_ID",
            new Dictionary<string, float> { { "Surprise", 0.5f } },
            speed: 1.1f
        );
    }
}

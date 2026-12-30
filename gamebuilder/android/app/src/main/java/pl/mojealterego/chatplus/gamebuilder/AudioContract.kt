package pl.mojealterego.chatplus.gamebuilder

/**
 * Punkt 8 planu MVP: kontrakt audio lokalnego (Oboe po stronie natywnej).
 *
 * Warstwa Kotlin nie zalezy jeszcze od biblioteki Oboe: zaleznosc
 * prefab/NDK wejdzie po intake licencji i tescie na urzadzeniu
 * (16 KB, ADPF/thermal). Do tego czasu obowiazuje kontrakt:
 * odtwarzanie gotowych plikow WAV z kolejki dialogow JSON IR
 * (gamebuilder/audio.py), bez syntezy w UI i bez pobierania wag.
 *
 * Zasady zgod glosowych (te same co w audio.py, fail-closed):
 * glos syntetyczny nie wymaga zgody; glos klonowany/nagrany osoby
 * tylko z wazna zgoda w rejestrze (consentRef), zakres synthesis/
 * cloning/commercial sprawdzany przed synteza, nie przy odtwarzaniu.
 */
enum class VoiceKind { SYNTHETIC, CLONED, RECORDED }

data class VoiceRef(
    val id: String,
    val kind: VoiceKind,
    val speaker: String? = null,
    val consentRef: String? = null,
) {
    /** Glos osoby bez consentRef nie moze wejsc do projektu. */
    val isUsableInProject: Boolean
        get() = kind == VoiceKind.SYNTHETIC || !consentRef.isNullOrBlank()
}

data class DialogueCue(
    val id: String,
    val sceneId: String,
    val speaker: String,
    val voiceId: String,
    /** Znormalizowany tekst PL z kolejki audio.py (napisy + TTS). */
    val normalizedText: String,
    /** Plik WAV w katalogu projektu, nazwa z hasha tekstu. */
    val wavFileName: String,
    val estSeconds: Double,
    /** true = cisza placeholder mocka, nie prawdziwa synteza. */
    val placeholder: Boolean,
)

enum class AudioPlaybackState { IDLE, PLAYING, PAUSED, ERROR }

/**
 * Silnik odtwarzania kwestii. Implementacja docelowa: Oboe (AAudio)
 * przez JNI, strumien low-latency, jeden glos naraz + ducking muzyki.
 * Implementacja placeholder: brak dzwieku, napisy z kolejki.
 */
interface AudioEngine {
    val state: AudioPlaybackState
    fun play(cue: DialogueCue)
    fun pause()
    fun resume()
    fun stop()
    fun release()
}

/** Placeholder-first: UI i napisy dzialaja przy 0 zl, bez Oboe. */
class SilentAudioEngine : AudioEngine {
    override var state: AudioPlaybackState = AudioPlaybackState.IDLE
        private set

    var currentCue: DialogueCue? = null
        private set

    override fun play(cue: DialogueCue) {
        currentCue = cue
        state = AudioPlaybackState.PLAYING
    }

    override fun pause() {
        if (state == AudioPlaybackState.PLAYING) {
            state = AudioPlaybackState.PAUSED
        }
    }

    override fun resume() {
        if (state == AudioPlaybackState.PAUSED) {
            state = AudioPlaybackState.PLAYING
        }
    }

    override fun stop() {
        currentCue = null
        state = AudioPlaybackState.IDLE
    }

    override fun release() = stop()
}

object OboeContract {
    /** Parametry strumienia docelowej implementacji natywnej. */
    const val SAMPLE_RATE_HZ = 16000
    const val CHANNELS = 1
    const val BITS_PER_SAMPLE = 16

    /** Wymagania przed wlaczeniem Oboe (intake + urzadzenie). */
    val prerequisites = listOf(
        "intake licencji Oboe (Apache-2.0 deklarowane) w intake/",
        "build NDK z wyrownaniem 16 KB (bramka ci/check_16kb.py)",
        "test na urzadzeniu: latencja, ADPF/thermal, ducking muzyki",
        "prawdziwy TTS po intake (Kokoro/Chatterbox) albo proces " +
            "zewnetrzny Piper za zapora IPC (GPL-3.0 deklarowane)",
    )
}

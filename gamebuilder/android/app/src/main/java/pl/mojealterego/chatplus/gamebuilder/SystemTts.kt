package pl.mojealterego.chatplus.gamebuilder

import android.content.Context
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import java.util.Locale

/**
 * Prawdziwy TTS systemowy Androida (android.speech.tts.TextToSpeech):
 * offline, bez wag, bez intake licencji, koszt 0 zl. Zastepuje mock
 * w module Glos; Kokoro/Chatterbox/Piper po intake licencji zostaja
 * opcjonalnym silnikiem wyzszej jakosci za tym samym kontraktem.
 * Logika stanow i kolejki: chatcore/tts_system.py (testowalna bez
 * urzadzenia). Stany bledu sa uczciwe: brak silnika, brak danych
 * jezykowych i jezyk nieobslugiwany to osobne stany, nigdy cicha
 * zamiana jezyka ani udawanie mowy. Klon glosu (voiceId) wymaga
 * jawnej zgody (consentGranted) - fail-closed jak w
 * chatcore/voice.py; glos systemowy zgody nie wymaga.
 */
internal enum class TtsState {
    UNINITIALIZED, INITIALIZING, READY, ENGINE_MISSING,
    LANGUAGE_MISSING, LANGUAGE_UNSUPPORTED, ERROR, SHUTDOWN
}

internal const val TTS_MAX_CHUNK_CHARS = 180

/** Dzielenie wypowiedzi na fragmenty <= limit silnika, po zdaniach. */
internal fun splitUtterance(
    text: String,
    maxChars: Int = TTS_MAX_CHUNK_CHARS
): List<String> {
    val cleaned = text.trim().replace(Regex("\\s+"), " ")
    if (cleaned.isEmpty()) return emptyList()
    val sentences = Regex("[^.!?…]+[.!?…]*")
        .findAll(cleaned).map { it.value.trim() }
        .filter { it.isNotEmpty() }
    val chunks = mutableListOf<String>()
    var current = ""
    for (sentence in sentences) {
        val pieces = mutableListOf<String>()
        var rest = sentence
        while (rest.length > maxChars) {
            var cut = rest.lastIndexOf(' ', maxChars)
            if (cut <= 0) cut = maxChars
            pieces.add(rest.substring(0, cut).trim())
            rest = rest.substring(cut).trim()
        }
        if (rest.isNotEmpty()) pieces.add(rest)
        for (piece in pieces) {
            current = when {
                current.isEmpty() -> piece
                current.length + 1 + piece.length <= maxChars ->
                    "$current $piece"
                else -> {
                    chunks.add(current)
                    piece
                }
            }
        }
    }
    if (current.isNotEmpty()) chunks.add(current)
    return chunks
}

internal class SystemTtsEngine(
    private val onState: (TtsState) -> Unit,
    private val onSpeaking: (Boolean) -> Unit
) {
    var state: TtsState = TtsState.UNINITIALIZED
        private set
    private var tts: TextToSpeech? = null
    private var language: String = "pl"
    private var counter = 0
    private val pending = mutableSetOf<String>()

    private fun publish(next: TtsState) {
        state = next
        onState(next)
    }

    fun initialize(context: Context, language: String) {
        if (state == TtsState.SHUTDOWN) {
            publish(TtsState.ERROR)
            return
        }
        this.language = language
        publish(TtsState.INITIALIZING)
        tts = TextToSpeech(context.applicationContext) { status ->
            if (status != TextToSpeech.SUCCESS) {
                // Brak silnika mowy na urzadzeniu - stan uczciwy.
                publish(TtsState.ENGINE_MISSING)
            } else {
                attachListener()
                applyLanguage(this.language)
            }
        }
    }

    private fun attachListener() {
        tts?.setOnUtteranceProgressListener(
            object : UtteranceProgressListener() {
                override fun onStart(utteranceId: String?) {
                    onSpeaking(true)
                }

                override fun onDone(utteranceId: String?) {
                    finish(utteranceId)
                }

                @Deprecated("Deprecated in Java")
                override fun onError(utteranceId: String?) {
                    finish(utteranceId)
                    publish(TtsState.ERROR)
                }

                override fun onError(
                    utteranceId: String?,
                    errorCode: Int
                ) {
                    finish(utteranceId)
                    publish(TtsState.ERROR)
                }
            })
    }

    private fun finish(utteranceId: String?) {
        if (utteranceId != null) pending.remove(utteranceId)
        if (pending.isEmpty()) onSpeaking(false)
    }

    fun setLanguage(language: String) {
        this.language = language
        if (state == TtsState.READY ||
            state == TtsState.LANGUAGE_MISSING ||
            state == TtsState.LANGUAGE_UNSUPPORTED ||
            state == TtsState.ERROR
        ) {
            applyLanguage(language)
        }
    }

    private fun applyLanguage(language: String) {
        val engine = tts
        if (engine == null) {
            publish(TtsState.ENGINE_MISSING)
            return
        }
        val locale = if (language == "en") Locale.ENGLISH
            else Locale("pl", "PL")
        when (engine.isLanguageAvailable(locale)) {
            TextToSpeech.LANG_MISSING_DATA ->
                publish(TtsState.LANGUAGE_MISSING)
            TextToSpeech.LANG_NOT_SUPPORTED ->
                publish(TtsState.LANGUAGE_UNSUPPORTED)
            else -> {
                val result = engine.setLanguage(locale)
                if (result == TextToSpeech.LANG_MISSING_DATA) {
                    publish(TtsState.LANGUAGE_MISSING)
                } else if (result ==
                    TextToSpeech.LANG_NOT_SUPPORTED
                ) {
                    publish(TtsState.LANGUAGE_UNSUPPORTED)
                } else {
                    publish(TtsState.READY)
                }
            }
        }
    }

    /**
     * Kolejkuje wypowiedzie. Zwraca liczbe fragmentow; 0 = nic nie
     * powiedziano (silnik niegotowy, pusty tekst albo klon bez
     * zgody - fail-closed).
     */
    fun speak(
        text: String,
        flush: Boolean = false,
        voiceId: String? = null,
        consentGranted: Boolean = false
    ): Int {
        val engine = tts
        if (state != TtsState.READY || engine == null) return 0
        if (voiceId != null && !consentGranted) return 0
        val chunks = splitUtterance(text)
        if (chunks.isEmpty()) return 0
        if (flush) {
            engine.stop()
            pending.clear()
        }
        var queued = 0
        chunks.forEachIndexed { index, chunk ->
            counter += 1
            val utteranceId = "chatplus-tts-$counter"
            val mode = if (flush && index == 0) {
                TextToSpeech.QUEUE_FLUSH
            } else {
                TextToSpeech.QUEUE_ADD
            }
            val result = engine.speak(chunk, mode, null, utteranceId)
            if (result == TextToSpeech.SUCCESS) {
                pending.add(utteranceId)
                queued += 1
            }
        }
        if (queued == 0) publish(TtsState.ERROR)
        return queued
    }

    fun stop() {
        tts?.stop()
        pending.clear()
        onSpeaking(false)
    }

    fun shutdown() {
        stop()
        tts?.shutdown()
        tts = null
        publish(TtsState.SHUTDOWN)
    }
}

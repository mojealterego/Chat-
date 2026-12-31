package pl.mojealterego.chatplus.gamebuilder

import android.Manifest
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Bundle
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer

/**
 * Prawdziwe STT systemowe Androida (android.speech.SpeechRecognizer):
 * bez wag, bez intake licencji, koszt 0 zl. Zastepuje sam kontrakt
 * w module Glos dla mowy na zywo; whisper.cpp po intake licencji i
 * wag zostaje opcjonalnym silnikiem offline za tym samym kontraktem.
 * Logika stanow: chatcore/stt_system.py (testowalna bez urzadzenia).
 * Stany bledu sa uczciwe: brak uslugi rozpoznawania, brak uprawnienia
 * RECORD_AUDIO, blad sieci, brak dopasowania i jezyk nieobslugiwany
 * to osobne stany, nigdy udawanie rozpoznawania. Audio nie jest
 * nagrywane ani zapisywane przez aplikacje - przez kontrakt
 * przechodzi wylacznie tekst (czesciowy i koncowy); czy usluga
 * systemowa przetwarza mowe lokalnie, czy sieciowo, zalezy od
 * urzadzenia i jej ustawien. Uprawnienie mikrofonu prosi UI tylko
 * po akcji uzytkownika; silnik jedynie sprawdza jego stan.
 * Wszystkie wywolania SpeechRecognizer musza isc z watku glownego
 * (UI Compose) - tak robi karta w VoiceCard.kt.
 */
internal enum class SttState {
    IDLE, LISTENING, ENGINE_MISSING, PERMISSION_MISSING,
    NETWORK_ERROR, NO_MATCH, LANGUAGE_UNSUPPORTED, ERROR, DESTROYED
}

/** Mapowanie kodow SpeechRecognizer.ERROR_* na stany UI. */
internal fun sttStateForError(code: Int): SttState = when (code) {
    SpeechRecognizer.ERROR_NETWORK_TIMEOUT,
    SpeechRecognizer.ERROR_NETWORK,
    SpeechRecognizer.ERROR_SERVER_DISCONNECTED ->
        SttState.NETWORK_ERROR
    SpeechRecognizer.ERROR_SPEECH_TIMEOUT,
    SpeechRecognizer.ERROR_NO_MATCH -> SttState.NO_MATCH
    SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS ->
        SttState.PERMISSION_MISSING
    SpeechRecognizer.ERROR_LANGUAGE_NOT_SUPPORTED,
    SpeechRecognizer.ERROR_LANGUAGE_UNAVAILABLE ->
        SttState.LANGUAGE_UNSUPPORTED
    else -> SttState.ERROR
}

internal class SystemSttEngine(
    private val onState: (SttState) -> Unit,
    private val onPartial: (String) -> Unit,
    private val onFinal: (String) -> Unit
) {
    var state: SttState = SttState.IDLE
        private set
    private var recognizer: SpeechRecognizer? = null
    private var language: String = "pl"

    private fun publish(next: SttState) {
        state = next
        onState(next)
    }

    /** Czy urzadzenie ma usluge rozpoznawania mowy. */
    fun isAvailable(context: Context): Boolean =
        SpeechRecognizer.isRecognitionAvailable(context)

    fun hasPermission(context: Context): Boolean =
        context.checkSelfPermission(Manifest.permission.RECORD_AUDIO) ==
            PackageManager.PERMISSION_GRANTED

    fun setLanguage(language: String) {
        // Usluga rozpoznaje w jezyku ustawionym przy starcie sesji;
        // zmiana jezyka w trakcie anuluje sesje zamiast udawac nowy.
        if (language != this.language &&
            state == SttState.LISTENING
        ) {
            cancel()
        }
        this.language = language
    }

    /**
     * Start sesji. Zwraca true tylko, gdy usluga naprawde slucha;
     * brak uslugi/uprawnienia to osobne stany i sesja nie powstaje.
     */
    fun start(context: Context, language: String): Boolean {
        if (state == SttState.DESTROYED ||
            state == SttState.LISTENING
        ) {
            return false
        }
        this.language = language
        if (!isAvailable(context)) {
            publish(SttState.ENGINE_MISSING)
            return false
        }
        if (!hasPermission(context)) {
            publish(SttState.PERMISSION_MISSING)
            return false
        }
        val engine = recognizer ?: try {
            SpeechRecognizer.createSpeechRecognizer(
                context.applicationContext
            ).also { created ->
                created.setRecognitionListener(listener)
                recognizer = created
            }
        } catch (failure: RuntimeException) {
            publish(SttState.ENGINE_MISSING)
            return false
        }
        val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
            .putExtra(
                RecognizerIntent.EXTRA_LANGUAGE_MODEL,
                RecognizerIntent.LANGUAGE_MODEL_FREE_FORM
            )
            .putExtra(
                RecognizerIntent.EXTRA_LANGUAGE,
                if (language == "en") "en-US" else "pl-PL"
            )
            .putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true)
            .putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1)
        publish(SttState.LISTENING)
        engine.startListening(intent)
        return true
    }

    private fun firstResult(results: Bundle?): String =
        results
            ?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
            ?.firstOrNull()
            ?.trim()
            .orEmpty()

    private val listener = object : RecognitionListener {
        override fun onReadyForSpeech(params: Bundle?) {}
        override fun onBeginningOfSpeech() {}
        override fun onRmsChanged(rmsdB: Float) {}
        // Bufor audio celowo ignorowany: nic nie nagrywamy/zapisujemy.
        override fun onBufferReceived(buffer: ByteArray?) {}
        override fun onEndOfSpeech() {}
        override fun onEvent(eventType: Int, params: Bundle?) {}

        override fun onPartialResults(partialResults: Bundle?) {
            if (state != SttState.LISTENING) return
            val text = firstResult(partialResults)
            if (text.isNotEmpty()) onPartial(text)
        }

        override fun onResults(results: Bundle?) {
            if (state != SttState.LISTENING) return
            val text = firstResult(results)
            if (text.isEmpty()) {
                publish(SttState.NO_MATCH)
            } else {
                publish(SttState.IDLE)
                onFinal(text)
            }
        }

        override fun onError(error: Int) {
            if (state != SttState.LISTENING) return
            publish(sttStateForError(error))
        }
    }

    /** Stop: koniec nasluchu, usluga jeszcze zwraca wynik koncowy. */
    fun stop() {
        if (state == SttState.LISTENING) recognizer?.stopListening()
    }

    /** Anulowanie porzuca sesje bez wyniku. */
    fun cancel() {
        if (state == SttState.LISTENING) {
            recognizer?.cancel()
            publish(SttState.IDLE)
        }
    }

    /** Zwolnienie zasobow uslugi przy opuszczeniu ekranu. */
    fun destroy() {
        recognizer?.cancel()
        recognizer?.destroy()
        recognizer = null
        publish(SttState.DESTROYED)
    }
}

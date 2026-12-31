package pl.mojealterego.chatplus.gamebuilder

import android.Manifest
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp

/**
 * Modul Glos: karta kontraktow potoku (GlosCard) + prawdziwy TTS
 * systemowy (SystemTts.kt) + prawdziwe STT systemowe
 * (SystemStt.kt) + petla glosowa czatu (chatcore/voice_loop.py).
 * Teksty z katalogu PL/EN (chatcore/i18n.py, klucze
 * karta.glos.tts.*, karta.glos.stt.* i karta.glos.petla.*).
 * TTS startuje przy wejsciu na ekran, STT dopiero po akcji
 * uzytkownika (przycisk Sluchaj; wtedy tez prosimy o uprawnienie
 * RECORD_AUDIO, nigdy przy wejsciu na ekran). Jezyk podaza za
 * ustawieniami PL/EN, shutdown/destroy przy opuszczeniu ekranu.
 * Stany silnikow pokazywane uczciwie, takze brak
 * uslugi/uprawnienia/dopasowania.
 *
 * Petla glosowa: rozpoznany (i edytowalny) tekst z STT wysylany
 * jest wspolnym chatExchange do tej samej historii czatu, ktora
 * pokazuje modul Czat (history + onAppend do DataStore
 * aktywnosci glownej); odpowiedz daje obecny silnik - zastepczy
 * fail-closed, jawnie oznaczony w tresci, bez udawania GGUF.
 * Ostatnia odpowiedz asystenta z historii odsluchuje karta TTS
 * tym samym silnikiem systemowym (Stop dziala).
 */
@Composable
internal fun VoiceCard(
    language: String,
    history: List<ChatMessage>,
    onAppend: (List<ChatMessage>) -> Unit
) {
    GlosCard(language)
    VoiceLoopCard(language)
    SystemSttCard(language, history, onAppend)
    SystemTtsCard(language, history)
}

@Composable
internal fun VoiceLoopCard(language: String) {
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(
                tr(language, "karta.glos.petla.tytul"),
                style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() }
            )
            Text(tr(language, "karta.glos.petla.opis"))
        }
    }
}

@Composable
internal fun SystemSttCard(
    language: String,
    history: List<ChatMessage>,
    onAppend: (List<ChatMessage>) -> Unit
) {
    val context = LocalContext.current
    var state by remember { mutableStateOf(SttState.IDLE) }
    var partial by remember { mutableStateOf("") }
    var transcript by remember { mutableStateOf("") }
    var cancelled by remember { mutableStateOf(false) }
    var hasResult by remember { mutableStateOf(false) }
    var sentToChat by remember { mutableStateOf(false) }
    val engine = remember {
        SystemSttEngine(
            onState = { state = it },
            onPartial = { partial = it },
            onFinal = { text ->
                transcript = text
                partial = ""
                hasResult = true
                sentToChat = false
            }
        )
    }
    // Uprawnienie mikrofonu prosimy wylacznie po kliknieciu Sluchaj.
    val permissionLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { granted ->
        if (granted) {
            engine.start(context, language)
        } else {
            state = SttState.PERMISSION_MISSING
        }
    }
    LaunchedEffect(language) { engine.setLanguage(language) }
    DisposableEffect(engine) {
        onDispose { engine.destroy() }
    }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(
                tr(language, "karta.glos.stt.tytul"),
                style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() }
            )
            Text(tr(language, "karta.glos.stt.opis"))
            Row(modifier = Modifier.padding(top = 8.dp)) {
                A11yButton(
                    onClick = {
                        cancelled = false
                        hasResult = false
                        sentToChat = false
                        if (engine.hasPermission(context)) {
                            engine.start(context, language)
                        } else {
                            permissionLauncher.launch(
                                Manifest.permission.RECORD_AUDIO)
                        }
                    },
                    contentDescription =
                        tr(language, "karta.glos.stt.sluchaj")
                ) { Text(tr(language, "karta.glos.stt.sluchaj")) }
                A11yOutlinedButton(
                    onClick = { engine.stop() },
                    modifier = Modifier.padding(start = 8.dp),
                    contentDescription =
                        tr(language, "karta.glos.stt.stop")
                ) { Text(tr(language, "karta.glos.stt.stop")) }
                A11yOutlinedButton(
                    onClick = {
                        engine.cancel()
                        partial = ""
                        cancelled = true
                    },
                    modifier = Modifier.padding(start = 8.dp),
                    contentDescription =
                        tr(language, "karta.glos.stt.anuluj")
                ) { Text(tr(language, "karta.glos.stt.anuluj")) }
            }
            if (partial.isNotEmpty()) {
                Text(
                    tr(language, "karta.glos.stt.czesciowy",
                        "tekst" to partial),
                    style = MaterialTheme.typography.bodyMedium,
                    modifier = Modifier
                        .padding(top = 8.dp)
                        .semantics {
                            liveRegion = LiveRegionMode.Polite
                        }
                )
            }
            OutlinedTextField(
                value = transcript,
                onValueChange = {
                    transcript = it
                    sentToChat = false
                },
                label = { Text(tr(language, "karta.glos.stt.pole")) },
                modifier = Modifier
                    .padding(vertical = 8.dp)
                    .semantics {
                        contentDescription =
                            tr(language, "karta.glos.stt.pole")
                    }
            )
            // Petla glosowa: edytowany tekst idzie do wspoldzielonej
            // historii czatu jak zwykla wiadomosc uzytkownika;
            // odpowiedz obecnego silnika (zastepczy fail-closed) dopisuje
            // chatExchange. W trakcie sluchania wysylka zablokowana,
            // zeby wynik koncowy nie nadpisal wyslanej wiadomosci.
            A11yButton(
                onClick = {
                    val messages = chatExchange(history, transcript)
                    if (messages.isNotEmpty()) {
                        onAppend(messages)
                        transcript = ""
                        hasResult = false
                        sentToChat = true
                    }
                },
                enabled = transcript.isNotBlank() &&
                    state != SttState.LISTENING,
                contentDescription =
                    tr(language, "karta.glos.petla.wyslij")
            ) { Text(tr(language, "karta.glos.petla.wyslij")) }
            if (transcript.isBlank() && !sentToChat) {
                Text(
                    tr(language, "karta.glos.petla.stan_pusty"),
                    style = MaterialTheme.typography.bodySmall,
                    modifier = Modifier.padding(top = 8.dp)
                )
            }
            Text(
                when {
                    state == SttState.LISTENING ->
                        tr(language, "karta.glos.stt.stan_slucham")
                    state == SttState.ENGINE_MISSING -> tr(
                        language, "karta.glos.stt.stan_brak_silnika")
                    state == SttState.PERMISSION_MISSING -> tr(
                        language,
                        "karta.glos.stt.stan_brak_uprawnienia")
                    state == SttState.NETWORK_ERROR ->
                        tr(language, "karta.glos.stt.stan_blad_sieci")
                    state == SttState.NO_MATCH -> tr(
                        language,
                        "karta.glos.stt.stan_brak_dopasowania")
                    state == SttState.LANGUAGE_UNSUPPORTED -> tr(
                        language,
                        "karta.glos.stt.stan_jezyk_nieobslugiwany")
                    state == SttState.ERROR ||
                        state == SttState.DESTROYED ->
                        tr(language, "karta.glos.stt.stan_blad")
                    sentToChat ->
                        tr(language, "karta.glos.petla.stan_wyslano")
                    cancelled ->
                        tr(language, "karta.glos.stt.stan_anulowano")
                    hasResult ->
                        tr(language, "karta.glos.stt.stan_wynik")
                    else -> tr(language, "karta.glos.stt.stan_gotowy")
                },
                style = MaterialTheme.typography.bodySmall,
                modifier = Modifier
                    .padding(top = 8.dp)
                    .semantics {
                        liveRegion = LiveRegionMode.Polite
                    }
            )
        }
    }
}

@Composable
internal fun SystemTtsCard(
    language: String,
    history: List<ChatMessage>
) {
    val context = LocalContext.current
    var state by remember { mutableStateOf(TtsState.UNINITIALIZED) }
    var speaking by remember { mutableStateOf(false) }
    var stopped by remember { mutableStateOf(false) }
    // Klucz katalogu ostatniego komunikatu petli (PL/EN z ustawien).
    var loopStatusKey by remember { mutableStateOf("") }
    val lastAnswer = lastAssistantText(history)
    var text by remember(language) {
        mutableStateOf(tr(language, "karta.glos.tts.przyklad"))
    }
    val engine = remember {
        SystemTtsEngine(
            onState = { state = it },
            onSpeaking = { speaking = it }
        )
    }
    LaunchedEffect(engine) { engine.initialize(context, language) }
    LaunchedEffect(language) { engine.setLanguage(language) }
    DisposableEffect(engine) {
        onDispose { engine.shutdown() }
    }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(
                tr(language, "karta.glos.tts.tytul"),
                style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() }
            )
            Text(tr(language, "karta.glos.tts.opis"))
            OutlinedTextField(
                value = text,
                onValueChange = { text = it },
                label = { Text(tr(language, "karta.glos.tts.pole")) },
                modifier = Modifier
                    .padding(vertical = 8.dp)
                    .semantics {
                        contentDescription =
                            tr(language, "karta.glos.tts.pole")
                    }
            )
            Row {
                A11yButton(
                    onClick = {
                        stopped = false
                        loopStatusKey = ""
                        engine.speak(text, flush = true)
                    },
                    contentDescription =
                        tr(language, "karta.glos.tts.powiedz")
                ) { Text(tr(language, "karta.glos.tts.powiedz")) }
                A11yOutlinedButton(
                    onClick = {
                        engine.stop()
                        stopped = true
                        loopStatusKey = ""
                    },
                    modifier = Modifier.padding(start = 8.dp),
                    contentDescription =
                        tr(language, "karta.glos.tts.stop")
                ) { Text(tr(language, "karta.glos.tts.stop")) }
            }
            Text(
                when {
                    speaking ->
                        tr(language, "karta.glos.tts.stan_mowi")
                    stopped && state == TtsState.READY ->
                        tr(language, "karta.glos.tts.stan_zatrzymano")
                    state == TtsState.READY ->
                        tr(language, "karta.glos.tts.stan_gotowy")
                    state == TtsState.ENGINE_MISSING ->
                        tr(language, "karta.glos.tts.stan_brak_silnika")
                    state == TtsState.LANGUAGE_MISSING ->
                        tr(language, "karta.glos.tts.stan_brak_jezyka")
                    state == TtsState.LANGUAGE_UNSUPPORTED -> tr(
                        language,
                        "karta.glos.tts.stan_jezyk_nieobslugiwany")
                    state == TtsState.ERROR ||
                        state == TtsState.SHUTDOWN ->
                        tr(language, "karta.glos.tts.stan_blad")
                    else -> tr(language, "karta.glos.tts.stan_start")
                },
                style = MaterialTheme.typography.bodySmall,
                modifier = Modifier.padding(top = 8.dp)
            )
            // Petla glosowa: ostatnia odpowiedz asystenta ze
            // wspoldzielonej historii czatu, odsluchiwana tym samym
            // TTS systemowym w jezyku ustawien PL/EN; Stop zatrzymuje
            // kolejke. Brak odpowiedzi albo niegotowy silnik to
            // uczciwy komunikat, nic nie jest mowione po cichu.
            Text(
                tr(language, "karta.glos.petla.ostatnia_naglowek"),
                style = MaterialTheme.typography.titleMedium,
                modifier = Modifier
                    .padding(top = 16.dp)
                    .semantics { heading() }
            )
            Text(
                lastAnswer ?: tr(
                    language, "karta.glos.petla.brak_odpowiedzi"),
                style = MaterialTheme.typography.bodyMedium,
                modifier = Modifier
                    .padding(top = 8.dp)
                    .semantics {
                        liveRegion = LiveRegionMode.Polite
                    }
            )
            Row(modifier = Modifier.padding(top = 8.dp)) {
                A11yButton(
                    onClick = {
                        val answer = lastAnswer
                        if (answer != null) {
                            stopped = false
                            val queued = engine.speak(
                                answer, flush = true)
                            loopStatusKey = if (queued > 0) {
                                "karta.glos.petla.stan_mowi_odpowiedz"
                            } else {
                                "karta.glos.petla.stan_tts_niegotowy"
                            }
                        }
                    },
                    enabled = lastAnswer != null,
                    contentDescription =
                        tr(language, "karta.glos.petla.odsluchaj")
                ) { Text(tr(language, "karta.glos.petla.odsluchaj")) }
                A11yOutlinedButton(
                    onClick = {
                        engine.stop()
                        stopped = true
                        loopStatusKey = ""
                    },
                    modifier = Modifier.padding(start = 8.dp),
                    contentDescription =
                        tr(language, "karta.glos.tts.stop")
                ) { Text(tr(language, "karta.glos.tts.stop")) }
            }
            if (loopStatusKey.isNotEmpty()) {
                Text(
                    tr(language, loopStatusKey),
                    style = MaterialTheme.typography.bodySmall,
                    modifier = Modifier
                        .padding(top = 8.dp)
                        .semantics {
                            liveRegion = LiveRegionMode.Polite
                        }
                )
            }
        }
    }
}

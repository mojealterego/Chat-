package pl.mojealterego.chatplus.gamebuilder

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.ui.platform.LocalContext
import kotlinx.coroutines.launch
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { ChatPlusApp() }
    }
}

internal data class ProjectPreview(
    val title: String,
    val archetype: String,
    val tier: String,
    val sceneTitles: List<String>,
    val rawJson: String
)

/**
 * Konsolidacja Chat+: nawigacja modulow w jednym szkielecie.
 * Moduly odpowiadaja mapie integracji 235 repozytoriow
 * (docs/INTEGRACJA-WSZYSTKICH.md, docs/STATUS.md).
 */
private enum class ChatModule(val key: String) {
    PULPIT("modul.pulpit"),
    CZAT("modul.czat"), AGENCI("modul.agenci"),
    PRZEGLADARKA("modul.przegladarka"),
    WORKFLOW("modul.workflow"), GAME("modul.game"),
    APP("modul.app"),
    FOTO("modul.foto"), WIDEO("modul.wideo"), GLOS("modul.glos"),
    MODELE("modul.modele"), MCP("modul.mcp"),
    CHMURA("modul.chmura"), SZUKAJ("modul.szukaj"),
    PAMIEC("modul.pamiec"), ZADANIA("modul.zadania"),
    NOTATKI("modul.notatki"), KALENDARZ("modul.kalendarz"),
    INTEGRACJA("modul.integracja"),
    PRYWATNOSC("modul.prywatnosc"), USTAWIENIA("modul.ustawienia"),
    WYDAJNOSC("modul.wydajnosc"),
    WYDANIE("modul.wydanie");

    fun label(language: String): String = tr(language, key)
}

@Composable
internal fun ChatPlusApp() {
    // Ustawienia (model: chatcore/settings.py, katalog tekstow
    // chatcore/i18n.py): jezyk PL/EN, skala tekstu, tryb ciemny.
    // Trwaly zapis: DataStore Preferences (PersistentStore.kt),
    // kontrakt zgodny z chatcore/settings.py.
    val context = LocalContext.current
    val store = remember { DataStorePersistentStore(context) }
    val scope = rememberCoroutineScope()
    val settings = store.settings.collectAsState(
        initial = AppSettings()).value
    val chatHistory = store.history.collectAsState(
        initial = emptyList()).value
    var module by remember { mutableStateOf(ChatModule.PULPIT) }
    val language = settings.language
    val textScale = settings.textScale
    val themeMode = settings.themeMode
    val dark = when (themeMode) {
        "dark" -> true
        "light" -> false
        else -> isSystemInDarkTheme()
    }
    MaterialTheme(
        colorScheme = if (dark) darkColorScheme() else lightColorScheme(),
        typography = scaledTypography(textScale)
    ) {
    Surface(modifier = Modifier.fillMaxSize()) {
    Column(modifier = Modifier.fillMaxSize()) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text("Chat+", style = MaterialTheme.typography.headlineMedium,
                modifier = Modifier.semantics { heading() })
            Text(
                tr(language, "naglowek.podtytul"),
                style = MaterialTheme.typography.bodyMedium
            )
        }
        Row(
            modifier = Modifier
                .horizontalScroll(rememberScrollState())
                .padding(horizontal = 16.dp)
        ) {
            ChatModule.values().forEach { m ->
                val label = m.label(language)
                if (m == module) {
                    A11yButton(onClick = { module = m },
                        modifier = Modifier.padding(end = 6.dp),
                        contentDescription =
                            tr(language, "a11y.modul_wybrany",
                                "nazwa" to label)) { Text(label) }
                } else {
                    A11yOutlinedButton(onClick = { module = m },
                        modifier = Modifier.padding(end = 6.dp),
                        contentDescription =
                            tr(language, "a11y.modul",
                                "nazwa" to label)) { Text(label) }
                }
            }
        }
        when (module) {
            ChatModule.PULPIT -> ModuleScreen {
                DashboardCard(language, store)
            }
            ChatModule.CZAT -> ModuleScreen {
                ChatCard(language, chatHistory) { messages ->
                    scope.launch { store.append(messages) }
                }
            }
            ChatModule.AGENCI -> ModuleScreen { AgentsRuntimeCard(language) }
            ChatModule.PRZEGLADARKA -> ModuleScreen { BrowserAgentCard(language) }
            ChatModule.WORKFLOW -> ModuleScreen { WorkflowCard(language) }
            ChatModule.GAME -> GameBuilderScreen(language)
            ChatModule.APP -> ModuleScreen { AppBuilderCard(language) }
            ChatModule.FOTO -> ModuleScreen { FotoCard(language) }
            ChatModule.WIDEO -> ModuleScreen { WideoCard(language) }
            ChatModule.GLOS -> ModuleScreen {
                // Petla glosowa: ta sama historia czatu co modul
                // Czat (chatHistory + append do DataStore).
                VoiceCard(language, chatHistory) { messages ->
                    scope.launch { store.append(messages) }
                }
            }
            ChatModule.MODELE -> ModuleScreen { ModeleCard(language) }
            ChatModule.MCP -> ModuleScreen { McpCard(language) }
            ChatModule.CHMURA -> ModuleScreen { CloudByokCard(language) }
            ChatModule.SZUKAJ -> ModuleScreen {
                SearchCard(language, chatHistory)
            }
            ChatModule.PAMIEC -> ModuleScreen {
                MemoryCard(language, store)
            }
            ChatModule.ZADANIA -> ModuleScreen {
                TasksCard(language, store)
            }
            ChatModule.NOTATKI -> ModuleScreen {
                NotesCard(language, store)
            }
            ChatModule.KALENDARZ -> ModuleScreen {
                CalendarCard(language, store)
            }
            ChatModule.INTEGRACJA -> ModuleScreen { IntegracjaCard(language) }
            ChatModule.PRYWATNOSC -> ModuleScreen { PrywatnoscCard(language) }
            ChatModule.WYDAJNOSC -> ModuleScreen { WydajnoscCard(language) }
            ChatModule.WYDANIE -> ModuleScreen { WydanieCard(language) }
            ChatModule.USTAWIENIA -> ModuleScreen {
                UstawieniaCard(
                    language = language,
                    onLanguage = { value ->
                        scope.launch {
                            store.update { it.copy(language = value) }
                        }
                    },
                    textScale = textScale,
                    onTextScale = { value ->
                        scope.launch {
                            store.update { it.copy(textScale = value) }
                        }
                    },
                    themeMode = themeMode,
                    onThemeMode = { value ->
                        scope.launch {
                            store.update { it.copy(themeMode = value) }
                        }
                    }
                )
            }
        }
    }
    }
    }
}

@Composable
internal fun UstawieniaCard(
    language: String,
    onLanguage: (String) -> Unit,
    textScale: Float,
    onTextScale: (Float) -> Unit,
    themeMode: String,
    onThemeMode: (String) -> Unit
) {
    // Ekran Ustawienia: jezyk PL/EN, rozmiar tekstu 85-150%,
    // tryb ciemny systemowy/jasny/ciemny. Model i walidacja:
    // chatcore/settings.py; teksty: chatcore/i18n.py.
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "ustawienia.tytul"),
                style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() })
            ChoiceRow(
                language,
                tr(language, "ustawienia.jezyk"),
                listOf(tr(language, "ustawienia.jezyk_pl"),
                    tr(language, "ustawienia.jezyk_en")),
                tr(language, if (language == "en")
                    "ustawienia.jezyk_en" else "ustawienia.jezyk_pl")
            ) { onLanguage(if (it == tr(language, "ustawienia.jezyk_en"))
                "en" else "pl") }
            Text(
                tr(language, "ustawienia.rozmiar_tekstu",
                    "procent" to (textScale * 100).toInt()),
                style = MaterialTheme.typography.titleSmall
            )
            Row(modifier = Modifier.padding(vertical = 4.dp)) {
                A11yOutlinedButton(
                    onClick = {
                        onTextScale((textScale - 0.05f).coerceAtLeast(0.85f)) },
                    contentDescription = tr(language, "a11y.zmniejsz",
                        "nazwa" to tr(language, "a11y.rozmiar_tekstu"))
                ) { Text("-") }
                A11yOutlinedButton(
                    onClick = {
                        onTextScale((textScale + 0.05f).coerceAtMost(1.50f)) },
                    modifier = Modifier.padding(start = 6.dp),
                    contentDescription = tr(language, "a11y.zwieksz",
                        "nazwa" to tr(language, "a11y.rozmiar_tekstu"))
                ) { Text("+") }
            }
            ChoiceRow(
                language,
                tr(language, "ustawienia.tryb_ciemny"),
                listOf(tr(language, "ustawienia.tryb_systemowy"),
                    tr(language, "ustawienia.tryb_jasny"),
                    tr(language, "ustawienia.tryb_ciemny_opcja")),
                tr(language, when (themeMode) {
                    "light" -> "ustawienia.tryb_jasny"
                    "dark" -> "ustawienia.tryb_ciemny_opcja"
                    else -> "ustawienia.tryb_systemowy"
                })
            ) {
                onThemeMode(when (it) {
                    tr(language, "ustawienia.tryb_jasny") -> "light"
                    tr(language, "ustawienia.tryb_ciemny_opcja") -> "dark"
                    else -> "system"
                })
            }
            Text(
                tr(language, "ustawienia.opis"),
                style = MaterialTheme.typography.bodySmall
            )
        }
    }
}

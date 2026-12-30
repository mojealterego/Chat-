package pl.mojealterego.chatplus.gamebuilder

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import org.json.JSONObject

@Composable
internal fun AppBuilderCard(language: String) {
    // App Builder (appbuilder/): Kreator Aplikacji analogiczny do
    // Kreatora Gier. Archetyp -> JSON IR aplikacji (ekrany, nawigacja,
    // formularze, dane, uprawnienia minimalne, AI policy) -> eksport
    // Kotlin/Compose i paczka offline .oxa. Integracja wszystkich
    // 235 repozytoriow: docs/INTEGRACJA-WSZYSTKICH.md.
    val archetypes = listOf(
        "lista-detail", "formularz", "dashboard", "czat", "sklep",
        "galeria-foto"
    )
    val screens = mapOf(
        "lista-detail" to tr(language, "karta.appbuilder.ekrany_lista"),
        "formularz" to tr(language, "karta.appbuilder.ekrany_formularz"),
        "dashboard" to tr(language, "karta.appbuilder.ekrany_dashboard"),
        "czat" to tr(language, "karta.appbuilder.ekrany_czat"),
        "sklep" to tr(language, "karta.appbuilder.ekrany_sklep"),
        "galeria-foto" to tr(language, "karta.appbuilder.ekrany_galeria")
    )
    var archetype by remember { mutableStateOf(archetypes[0]) }
    fun appJson(a: String) =
        "{\"ir_version\":\"1.0\",\"project\":{\"title\":\"$a\"," +
            "\"archetype\":\"$a\"},\"screens\":[]}"
    val journal = remember { ProjectJournalState(appJson(archetypes[0])) }
    var journalTick by remember { mutableStateOf(0) }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.appbuilder.tytul"), style = MaterialTheme.typography.titleLarge)
            Text(tr(language, "karta.appbuilder.podtytul"))
            ChoiceRow(language, tr(language, "karta.appbuilder.archetyp"), archetypes, archetype) {
                archetype = it
                journal.apply("archetype", appJson(it)); journalTick++
            }
            Text(tr(language, "karta.appbuilder.ekrany", "ekrany" to (screens[archetype] ?: "")))
            Text(
                tr(language, "karta.appbuilder.stopka"),
                style = MaterialTheme.typography.bodySmall
            )
        }
    }
    UndoRedoBar(language, journal, journalTick) { restored ->
        val a = runCatching {
            JSONObject(restored).getJSONObject("project")
                .optString("archetype")
        }.getOrDefault("")
        if (a in archetypes) archetype = a
        journalTick++
    }
    ProjectsCard(language, "app", appJson(archetype)) { loaded ->
        journal.apply("load", loaded); journalTick++
        val loadedArchetype = runCatching {
            JSONObject(loaded).getJSONObject("project")
                .optString("archetype")
        }.getOrDefault("")
        if (loadedArchetype in archetypes) archetype = loadedArchetype
    }
}

@Composable
internal fun ChatCard(
    language: String,
    history: List<ChatMessage>,
    onAppend: (List<ChatMessage>) -> Unit
) {
    // Czat lokalny (rdzen): kontrakt ModelEngine jak chatcore/contracts.py.
    // Domyslnie mock deterministyczny; prawdziwy silnik llama.cpp JNI
    // (commit f7b4d5d) wlaczy sie po intake wag GGUF (SHA-256 w katalogu)
    // i buildzie natywnym — patrz NATIVE-LLAMA.md. Fail-closed: bez
    // modelu nie udajemy odpowiedzi.
    val engine = remember { MockModelEngine() }
    val native = remember { LlamaCppModelEngine(null, null) }
    var input by remember { mutableStateOf("") }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.czat.tytul"), style = MaterialTheme.typography.titleLarge)
            Text(tr(language, "karta.czat.silnik",
                "silnik" to engine.name,
                "stan" to (native.modelStatus()["state"] ?: "")))
            history.forEach { (role, text) ->
                Text("${if (role == "user") tr(language, "karta.czat.ty") else "Chat+"}: $text")
            }
            OutlinedTextField(
                value = input,
                onValueChange = { input = it },
                label = { Text(tr(language, "karta.czat.wiadomosc")) },
                modifier = Modifier.semantics {
                    contentDescription =
                        tr(language, "a11y.wiadomosc") })
            A11yButton(onClick = {
                val text = input.trim()
                if (text.isNotEmpty()) {
                    val pairs = history.map { it.role to it.text }
                    val answer = engine.generate(buildChatPrompt(pairs, text))
                    onAppend(listOf(
                        ChatMessage("user", text),
                        ChatMessage("assistant", answer)))
                    input = ""
                }
            }) { Text(tr(language, "akcja.wyslij")) }
        }
    }
}

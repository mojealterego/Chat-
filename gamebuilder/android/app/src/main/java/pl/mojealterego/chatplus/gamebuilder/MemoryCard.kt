package pl.mojealterego.chatplus.gamebuilder

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.launch

// Pamiec dlugoterminowa czatu: fakty tylko za zgoda uzytkownika,
// propozycje modelu czekaja na zatwierdzenie, przeglad/edycja/
// usuwanie, podglad wstrzykiwania do kontekstu w limicie tokenow.
// Odpowiednik chatcore/long_term_memory.py; zapis DataStore
// (PersistentStore.kt, MemoryStore), sekrety odrzucane.

internal const val MEMORY_TOKEN_BUDGET = 512

internal fun estimateMemoryTokens(text: String): Int =
    if (text.isEmpty()) 0 else maxOf(1, (text.length + 3) / 4)

internal fun memoryContextPreview(
    facts: List<MemoryFact>, budget: Int = MEMORY_TOKEN_BUDGET
): Pair<String, Int> {
    val header = "Pamiec dlugoterminowa (fakty zatwierdzone):"
    var used = estimateMemoryTokens(header)
    val lines = mutableListOf<String>()
    for (fact in facts.sortedByDescending { it.pinned }) {
        val line = "- " + fact.text
        val cost = estimateMemoryTokens(line)
        if (used + cost <= budget) {
            lines.add(line)
            used += cost
        }
    }
    val text = if (lines.isEmpty()) ""
        else (listOf(header) + lines).joinToString("\n")
    return text to if (text.isEmpty()) 0
        else estimateMemoryTokens(text)
}

@Composable
internal fun MemoryCard(language: String, store: MemoryStore) {
    val scope = rememberCoroutineScope()
    val facts = store.facts.collectAsState(
        initial = emptyList()).value
    val pending = store.pendingFacts.collectAsState(
        initial = emptyList()).value
    var draft by remember { mutableStateOf("") }
    var consent by remember { mutableStateOf(false) }
    var editingId by remember { mutableStateOf<String?>(null) }
    var error by remember { mutableStateOf(false) }
    val (contextText, contextTokens) = memoryContextPreview(facts)
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.pamiec.tytul"),
                style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() })
            Text(tr(language, "karta.pamiec.intro"))
            OutlinedTextField(
                value = draft,
                onValueChange = { draft = it },
                label = { Text(tr(language, "karta.pamiec.nowy")) },
                modifier = Modifier.semantics {
                    contentDescription =
                        tr(language, "a11y.pamiec")
                })
            A11yOutlinedButton(onClick = { consent = !consent }) {
                Text(tr(language, if (consent)
                    "karta.pamiec.zgoda_tak"
                    else "karta.pamiec.zgoda_nie"))
            }
            A11yButton(onClick = {
                scope.launch {
                    val editing = editingId
                    error = if (editing != null) {
                        val ok = store.editFact(editing, draft)
                        if (ok) {
                            editingId = null
                            draft = ""
                        }
                        !ok
                    } else {
                        val ok = store.addFact(
                            MemoryFact(
                                "fakt-" + draft.hashCode()
                                    .toString(16), draft),
                            consent)
                        if (ok) draft = ""
                        !ok
                    }
                }
            }) {
                Text(tr(language, if (editingId != null)
                    "karta.pamiec.zapisz"
                    else "karta.pamiec.dodaj"))
            }
            if (error) {
                Text(tr(language, "karta.pamiec.blad"))
            }
            Text(tr(language, "karta.pamiec.lista",
                "liczba" to facts.size),
                style = MaterialTheme.typography.titleSmall)
            if (facts.isEmpty()) {
                Text(tr(language, "karta.pamiec.pusta"))
            }
            facts.forEach { fact ->
                Text("- " + fact.text)
                A11yOutlinedButton(onClick = {
                    scope.launch {
                        store.setFactPinned(fact.id, !fact.pinned)
                    }
                }) {
                    Text(tr(language, if (fact.pinned)
                        "karta.pamiec.odepnij"
                        else "karta.pamiec.przypnij"))
                }
                A11yOutlinedButton(onClick = {
                    editingId = fact.id
                    draft = fact.text
                }) { Text(tr(language, "karta.pamiec.edytuj")) }
                A11yOutlinedButton(onClick = {
                    scope.launch {
                        store.deleteFact(fact.id, "USUN")
                    }
                }) { Text(tr(language, "karta.pamiec.usun")) }
            }
            Text(tr(language, "karta.pamiec.oczekujace",
                "liczba" to pending.size),
                style = MaterialTheme.typography.titleSmall)
            pending.forEach { fact ->
                Text("- " + fact.text)
                A11yButton(onClick = {
                    scope.launch { store.approveFact(fact.id) }
                }) {
                    Text(tr(language, "karta.pamiec.zatwierdz"))
                }
                A11yOutlinedButton(onClick = {
                    scope.launch { store.rejectFact(fact.id) }
                }) { Text(tr(language, "karta.pamiec.odrzuc")) }
            }
            Text(tr(language, "karta.pamiec.kontekst",
                "limit" to MEMORY_TOKEN_BUDGET,
                "uzyto" to contextTokens),
                style = MaterialTheme.typography.titleSmall)
            if (contextText.isNotEmpty()) {
                Text(contextText,
                    style = MaterialTheme.typography.bodySmall)
            }
            Text(tr(language, "karta.pamiec.stopka"),
                style = MaterialTheme.typography.bodySmall)
        }
    }
}

package pl.mojealterego.chatplus.gamebuilder

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import java.security.MessageDigest

/**
 * Dziennik transakcji projektu w UI (odpowiednik
 * chatcore/transactions.py): migawki JSON IR, undo/redo,
 * hash stanu i lancuch hashy wpisow. Undo/redo dopisuje wpis,
 * nie kasuje historii; nowa zmiana czysci stos redo.
 */
internal class ProjectJournalState(initial: String) {
    var state: String = initial
        private set
    private val undoStack = mutableListOf<String>()
    private val redoStack = mutableListOf<String>()
    val entries = mutableListOf<String>()
    private var seq = 0

    init { record("init", null, hash(state)) }

    val canUndo: Boolean get() = undoStack.isNotEmpty()
    val canRedo: Boolean get() = redoStack.isNotEmpty()
    val stateHash: String get() = hash(state)

    private fun hash(text: String): String =
        MessageDigest.getInstance("SHA-256")
            .digest(text.toByteArray(Charsets.UTF_8))
            .joinToString("") { "%02x".format(it) }

    private fun record(label: String, before: String?, after: String) {
        seq++
        val prev = entries.lastOrNull()?.substringAfterLast("|")
            ?: "0".repeat(64)
        val body = "$seq|$label|${before ?: ""}|$after|$prev"
        entries.add("$body|${hash(body)}")
    }

    fun apply(label: String, newState: String) {
        if (newState == state) return
        val before = stateHash
        undoStack.add(state)
        redoStack.clear()
        state = newState
        record(label, before, stateHash)
    }

    fun undo(): String? {
        if (undoStack.isEmpty()) return null
        val before = stateHash
        redoStack.add(state)
        state = undoStack.removeAt(undoStack.lastIndex)
        record("undo", before, stateHash)
        return state
    }

    fun redo(): String? {
        if (redoStack.isEmpty()) return null
        val before = stateHash
        undoStack.add(state)
        state = redoStack.removeAt(redoStack.lastIndex)
        record("redo", before, stateHash)
        return state
    }
}

@Composable
internal fun UndoRedoBar(
    language: String,
    journal: ProjectJournalState,
    tick: Int,
    onRestore: (String) -> Unit
) {
    // tick wymusza rekompozycje po zmianie dziennika spoza karty.
    @Suppress("UNUSED_EXPRESSION") tick
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.undo.tytul"),
                style = MaterialTheme.typography.titleLarge)
            Text(tr(language, "karta.undo.stan",
                "liczba" to journal.entries.size,
                "hash" to journal.stateHash.take(12)))
            Row(modifier = Modifier.padding(vertical = 4.dp)) {
                A11yOutlinedButton(
                    onClick = { journal.undo()?.let(onRestore) },
                    enabled = journal.canUndo,
                    contentDescription = tr(language, "karta.undo.cofnij")
                ) { Text(tr(language, "karta.undo.cofnij")) }
                A11yOutlinedButton(
                    onClick = { journal.redo()?.let(onRestore) },
                    enabled = journal.canRedo,
                    modifier = Modifier.padding(start = 6.dp),
                    contentDescription = tr(language, "karta.undo.ponow")
                ) { Text(tr(language, "karta.undo.ponow")) }
            }
            if (!journal.canUndo && !journal.canRedo) {
                Text(tr(language, "karta.undo.brak"),
                    style = MaterialTheme.typography.bodySmall)
            }
            Text(tr(language, "karta.undo.stopka"),
                style = MaterialTheme.typography.bodySmall)
        }
    }
}

/**
 * Ekran adaptera chmurowego BYOK (odpowiednik
 * chatcore/cloud_adapter.py): domyslnie off, klucz tylko
 * z Android Keystore (tu tylko status), bramka kosztu
 * confirmOverUsd i budzetu sesji fail-closed, mock offline
 * niczego nie wysyla.
 */
@Composable
internal fun CloudByokCard(language: String) {
    var enabled by remember { mutableStateOf(false) }
    var confirmed by remember { mutableStateOf(false) }
    var spent by remember { mutableStateOf(0.0) }
    var result by remember { mutableStateOf("") }
    val confirmOverUsd = 0.10
    val budgetUsd = 1.0
    val estimatedCostUsd = 0.25
    val keyInKeystore = false
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.chmura.tytul"),
                style = MaterialTheme.typography.titleLarge)
            Text(tr(language, "karta.chmura.intro"))
            A11yOutlinedButton(onClick = { enabled = !enabled }) {
                Text(tr(language, if (enabled)
                    "karta.chmura.wlaczony" else "karta.chmura.wylaczony"))
            }
            Text(tr(language, "karta.chmura.prog",
                "prog" to "%.2f".format(confirmOverUsd),
                "budzet" to "%.2f".format(budgetUsd),
                "wydano" to "%.2f".format(spent)))
            Text(tr(language, "karta.chmura.koszt",
                "koszt" to "%.2f".format(estimatedCostUsd)))
            A11yOutlinedButton(onClick = { confirmed = !confirmed }) {
                Text(tr(language, if (confirmed)
                    "karta.chmura.zgoda_tak" else "karta.chmura.zgoda_nie"))
            }
            A11yButton(onClick = {
                result = when {
                    !enabled -> tr(language, "karta.chmura.zablokowane_off")
                    estimatedCostUsd > confirmOverUsd && !confirmed ->
                        tr(language, "karta.chmura.zablokowane_koszt")
                    spent + estimatedCostUsd > budgetUsd ->
                        tr(language, "karta.chmura.zablokowane_budzet")
                    !keyInKeystore ->
                        tr(language, "karta.chmura.zablokowane_klucz")
                    else -> {
                        spent += estimatedCostUsd
                        tr(language, "karta.chmura.wynik",
                            "tekst" to "mock-byok",
                            "koszt" to "%.2f".format(estimatedCostUsd))
                    }
                }
            }) { Text(tr(language, "karta.chmura.test")) }
            if (result.isNotEmpty()) Text(result)
            Text(tr(language, "karta.chmura.stopka"),
                style = MaterialTheme.typography.bodySmall)
        }
    }
}

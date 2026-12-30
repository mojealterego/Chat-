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
import java.text.Normalizer

// Notatki lokalne z tagami i wyszukiwaniem: odpowiednik
// chatcore/notes.py, zapis DataStore (PersistentStore.kt,
// NoteStore, klucz notes_local). Wyszukiwanie prefiksowe AND
// bez znakow diakrytycznych po tytule, tagach i tresci;
// przypiete najpierw. Nic nie wychodzi poza urzadzenie,
// sekrety odrzucane, usuwanie za potwierdzeniem.

internal fun foldNoteText(text: String): String =
    Normalizer.normalize(
        text.replace('ł', 'l').replace('Ł', 'L'),
        Normalizer.Form.NFD)
        .replace(Regex("\\p{Mn}+"), "").lowercase()

internal fun noteMatches(note: LocalNote, query: String): Boolean {
    val terms = foldNoteText(query).split(Regex("\\s+"))
        .filter { it.isNotEmpty() }
    if (terms.isEmpty()) return true
    val titleWords = foldNoteText(note.title).split(Regex("\\s+"))
    val bodyWords = foldNoteText(note.body).split(Regex("\\s+"))
    return terms.all { term ->
        titleWords.any { it.startsWith(term) } ||
            note.tags.any { it.startsWith(term) } ||
            bodyWords.any { it.startsWith(term) }
    }
}

@Composable
internal fun NotesCard(language: String, store: NoteStore) {
    val scope = rememberCoroutineScope()
    val notes = store.notes.collectAsState(
        initial = emptyList()).value
    var draftTitle by remember { mutableStateOf("") }
    var draftBody by remember { mutableStateOf("") }
    var draftTags by remember { mutableStateOf("") }
    var query by remember { mutableStateOf("") }
    var error by remember { mutableStateOf(false) }
    val visible = notes.filter { noteMatches(it, query) }
        .sortedByDescending { it.pinned }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.notatki.tytul"),
                style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() })
            Text(tr(language, "karta.notatki.intro"))
            OutlinedTextField(
                value = draftTitle,
                onValueChange = { draftTitle = it },
                label = { Text(tr(language, "karta.notatki.tytul_pole")) },
                modifier = Modifier.semantics {
                    contentDescription =
                        tr(language, "a11y.notatki")
                })
            OutlinedTextField(
                value = draftBody,
                onValueChange = { draftBody = it },
                label = { Text(tr(language, "karta.notatki.tresc_pole")) })
            OutlinedTextField(
                value = draftTags,
                onValueChange = { draftTags = it },
                label = { Text(tr(language, "karta.notatki.tagi_pole")) })
            A11yButton(onClick = {
                scope.launch {
                    val ok = store.addNote(LocalNote(
                        id = "notatka-" + System.currentTimeMillis(),
                        title = draftTitle, body = draftBody,
                        tags = draftTags.split(",")
                            .map { it.trim() }
                            .filter { it.isNotEmpty() }))
                    if (ok) {
                        draftTitle = ""
                        draftBody = ""
                        draftTags = ""
                    }
                    error = !ok
                }
            }) { Text(tr(language, "karta.notatki.dodaj")) }
            if (error) {
                Text(tr(language, "karta.notatki.blad"))
            }
            OutlinedTextField(
                value = query,
                onValueChange = { query = it },
                label = { Text(tr(language, "karta.notatki.szukaj_pole")) })
            Text(tr(language, "karta.notatki.lista",
                "liczba" to visible.size),
                style = MaterialTheme.typography.titleSmall)
            if (visible.isEmpty()) {
                Text(tr(language, "karta.notatki.pusta"))
            }
            visible.forEach { note ->
                Text((if (note.pinned) "[*] " else "- ") + note.title +
                    if (note.tags.isEmpty()) ""
                    else " #" + note.tags.joinToString(" #"))
                if (note.body.isNotBlank()) {
                    Text(note.body,
                        style = MaterialTheme.typography.bodySmall)
                }
                A11yOutlinedButton(onClick = {
                    scope.launch {
                        store.setNotePinned(note.id, !note.pinned)
                    }
                }) {
                    Text(tr(language, if (note.pinned)
                        "karta.notatki.odepnij"
                        else "karta.notatki.przypnij"))
                }
                A11yOutlinedButton(onClick = {
                    scope.launch {
                        store.deleteNote(note.id, "USUN")
                    }
                }) { Text(tr(language, "karta.notatki.usun")) }
            }
            Text(tr(language, "karta.notatki.stopka"),
                style = MaterialTheme.typography.bodySmall)
        }
    }
}

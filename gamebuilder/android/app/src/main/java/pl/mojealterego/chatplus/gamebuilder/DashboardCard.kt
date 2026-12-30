package pl.mojealterego.chatplus.gamebuilder

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import java.time.LocalDate
import java.time.ZoneOffset

// Pulpit dnia: agregacja zadan, kalendarza, notatek, projektow
// i statusu bramek wydania; odpowiednik chatcore/dashboard.py.
// Tylko odczyt z DataStore i FileProjectStore, offline; bramki
// jak docs/WYDANIE.md (6 przeszlo, 4 czeka, 0 fail), swieze
// sprawdzenie robi release_gate poza aplikacja.

@Composable
internal fun DashboardCard(
    language: String,
    store: DataStorePersistentStore
) {
    val context = LocalContext.current
    val tasks = store.tasks.collectAsState(
        initial = emptyList()).value
    val notes = store.notes.collectAsState(
        initial = emptyList()).value
    val events = store.events.collectAsState(
        initial = emptyList()).value
    val projects = remember {
        val projectStore = FileProjectStore(context)
        projectStore.list("game") to projectStore.list("app")
    }
    val today = LocalDate.now(ZoneOffset.UTC)
    val nowMinute = System.currentTimeMillis() / 60000
    val dayStart = today.atStartOfDay(ZoneOffset.UTC)
        .toEpochSecond() / 60
    val overdue = tasks.count {
        !it.done && it.dueEpochMinute != null &&
            it.dueEpochMinute < nowMinute
    }
    val dueToday = tasks.count {
        !it.done && it.dueEpochMinute != null &&
            it.dueEpochMinute in dayStart until dayStart + 24 * 60
    }
    val upcoming = tasks.count {
        !it.done && it.dueEpochMinute != null &&
            it.dueEpochMinute >= dayStart + 24 * 60
    }
    fun occurrencesOn(dayOffset: Long): Int {
        val lo = dayStart + dayOffset * 24 * 60
        val hi = lo + 24 * 60
        return events.sumOf { event ->
            eventOccurrences(event).count { occ ->
                occ.first < hi && occ.second > lo
            }
        }
    }
    val conflicts = conflictingEventIds(events).size
    val attention = overdue + conflicts +
        tasks.count {
            !it.done && it.priority == "high" &&
                it.dueEpochMinute != null &&
                it.dueEpochMinute in dayStart until dayStart + 24 * 60
        }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.pulpit.tytul"),
                style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() })
            Text(tr(language, "karta.pulpit.intro"),
                style = MaterialTheme.typography.bodySmall)
            Text(tr(language, "karta.pulpit.uwaga",
                "liczba" to attention),
                style = MaterialTheme.typography.titleMedium)
            if (attention == 0 && tasks.isEmpty() &&
                events.isEmpty() && notes.isEmpty()) {
                Text(tr(language, "karta.pulpit.pusta"),
                    style = MaterialTheme.typography.bodyMedium)
            }
            Text(tr(language, "karta.pulpit.zadania",
                "zalegle" to overdue, "dzis" to dueToday,
                "nadchodzace" to upcoming))
            tasks.filter { !it.done }
                .sortedBy { it.dueEpochMinute ?: Long.MAX_VALUE }
                .take(5)
                .forEach { task -> Text("- " + task.title) }
            Text(tr(language, "karta.pulpit.kalendarz",
                "dzis" to occurrencesOn(0),
                "jutro" to occurrencesOn(1),
                "konflikty" to conflicts))
            Text(tr(language, "karta.pulpit.notatki",
                "liczba" to notes.size,
                "przypiete" to notes.count { it.pinned }))
            notes.filter { it.pinned }.take(5)
                .forEach { note -> Text("- " + note.title) }
            Text(tr(language, "karta.pulpit.projekty",
                "gry" to projects.first.size,
                "aplikacje" to projects.second.size))
            Text(tr(language, "karta.pulpit.bramki",
                "przeszlo" to 6, "razem" to 10,
                "czeka" to 4, "fail" to 0))
            Text(tr(language, "karta.pulpit.stopka"),
                style = MaterialTheme.typography.bodySmall)
        }
    }
}

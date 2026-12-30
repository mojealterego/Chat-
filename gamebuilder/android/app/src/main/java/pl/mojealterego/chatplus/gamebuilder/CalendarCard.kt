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
import java.time.LocalDateTime
import java.time.format.DateTimeFormatter

// Kalendarz lokalny: wydarzenia, powtarzalnosc, konflikty;
// odpowiednik chatcore/calendar_local.py, zapis DataStore
// (PersistentStore.kt, EventStore, klucz calendar_local).
// Konflikty liczone na wystapieniach rozwijanych na 30 dni
// w przod; nic nie wychodzi poza urzadzenie, sekrety
// odrzucane, usuwanie za potwierdzeniem.

internal fun eventOccurrences(
    event: LocalEvent, horizonDays: Long = 30
): List<Pair<Long, Long>> {
    val duration = event.endEpochMinute - event.startEpochMinute
    val stepMinutes = when (event.recurrence) {
        "daily" -> 24L * 60
        "weekly" -> 7L * 24 * 60
        "monthly" -> 30L * 24 * 60
        "yearly" -> 365L * 24 * 60
        else -> 0L
    }
    if (stepMinutes == 0L) {
        return listOf(event.startEpochMinute to event.endEpochMinute)
    }
    val out = mutableListOf<Pair<Long, Long>>()
    var start = event.startEpochMinute
    val limit = event.startEpochMinute + horizonDays * 24 * 60
    while (start <= limit && out.size < 500) {
        out.add(start to start + duration)
        start += stepMinutes
    }
    return out
}

internal fun conflictingEventIds(events: List<LocalEvent>): Set<String> {
    val occ = events.flatMap { event ->
        eventOccurrences(event).map { event.id to it } }
    val bad = mutableSetOf<String>()
    for (i in occ.indices) {
        for (j in i + 1 until occ.size) {
            val a = occ[i]
            val b = occ[j]
            if (a.first == b.first) continue
            if (a.second.first < b.second.second &&
                b.second.first < a.second.second) {
                bad.add(a.first)
                bad.add(b.first)
            }
        }
    }
    return bad
}

internal fun eventLabel(
    event: LocalEvent, language: String, conflict: Boolean
): String {
    val at = LocalDateTime.ofEpochSecond(
        event.startEpochMinute * 60, 0, java.time.ZoneOffset.UTC)
    val now = LocalDateTime.now(java.time.ZoneOffset.UTC)
    val tags = buildString {
        if (at.toLocalDate() == now.toLocalDate()) {
            append(" [").append(
                tr(language, "karta.kalendarz.dzis")).append("]")
        }
        if (conflict) {
            append(" [").append(
                tr(language, "karta.kalendarz.konflikt")).append("]")
        }
    }
    return " (" + at.format(
        DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm")) + ")" +
        " [" + event.recurrence + "]" + tags
}

@Composable
internal fun CalendarCard(language: String, store: EventStore) {
    val scope = rememberCoroutineScope()
    val events = store.events.collectAsState(
        initial = emptyList()).value
    var draft by remember { mutableStateOf("") }
    var startDays by remember { mutableStateOf(0L) }
    var recurrence by remember { mutableStateOf("none") }
    var allDay by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf(false) }
    val conflicts = conflictingEventIds(events)
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.kalendarz.tytul"),
                style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() })
            Text(tr(language, "karta.kalendarz.intro"))
            OutlinedTextField(
                value = draft,
                onValueChange = { draft = it },
                label = { Text(tr(language, "karta.kalendarz.nowe")) },
                modifier = Modifier.semantics {
                    contentDescription =
                        tr(language, "a11y.kalendarz")
                })
            A11yOutlinedButton(onClick = { startDays = 0L }) {
                Text(tr(language, "karta.kalendarz.termin_dzis"))
            }
            A11yOutlinedButton(onClick = { startDays = 1L }) {
                Text(tr(language, "karta.kalendarz.termin_jutro"))
            }
            A11yOutlinedButton(onClick = { startDays = 7L }) {
                Text(tr(language, "karta.kalendarz.termin_tydzien"))
            }
            A11yOutlinedButton(onClick = {
                recurrence = when (recurrence) {
                    "none" -> "daily"
                    "daily" -> "weekly"
                    "weekly" -> "monthly"
                    "monthly" -> "yearly"
                    else -> "none"
                }
            }) {
                Text(tr(language, "karta.kalendarz.powtarzanie",
                    "nazwa" to recurrence))
            }
            A11yOutlinedButton(onClick = { allDay = !allDay }) {
                Text(tr(language, "karta.kalendarz.calodniowe",
                    "stan" to if (allDay) "TAK" else "NIE"))
            }
            A11yButton(onClick = {
                scope.launch {
                    val base = LocalDateTime.now(
                        java.time.ZoneOffset.UTC).plusDays(startDays)
                    val start = if (allDay) {
                        base.toLocalDate().atStartOfDay()
                    } else {
                        base.withHour(9).withMinute(0)
                            .withSecond(0).withNano(0)
                    }
                    val startMinute = start.toEpochSecond(
                        java.time.ZoneOffset.UTC) / 60
                    val endMinute = startMinute +
                        if (allDay) 24L * 60 else 60L
                    val ok = store.addEvent(LocalEvent(
                        id = "wydarzenie-" +
                            System.currentTimeMillis(),
                        title = draft,
                        startEpochMinute = startMinute,
                        endEpochMinute = endMinute,
                        allDay = allDay, recurrence = recurrence))
                    if (ok) draft = ""
                    error = !ok
                }
            }) { Text(tr(language, "karta.kalendarz.dodaj")) }
            if (error) {
                Text(tr(language, "karta.kalendarz.blad"))
            }
            Text(tr(language, "karta.kalendarz.lista",
                "liczba" to events.size),
                style = MaterialTheme.typography.titleSmall)
            if (events.isEmpty()) {
                Text(tr(language, "karta.kalendarz.pusta"))
            }
            events.sortedBy { it.startEpochMinute }.forEach { event ->
                Text("- " + event.title + eventLabel(
                    event, language, event.id in conflicts))
                A11yOutlinedButton(onClick = {
                    scope.launch {
                        store.deleteEvent(event.id, "USUN")
                    }
                }) { Text(tr(language, "karta.kalendarz.usun")) }
            }
            Text(tr(language, "karta.kalendarz.stopka"),
                style = MaterialTheme.typography.bodySmall)
        }
    }
}

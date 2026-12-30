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

// Zadania i przypomnienia lokalne: lista, terminy, priorytety,
// powtarzalnosc; odpowiednik chatcore/tasks.py, zapis DataStore
// (PersistentStore.kt, TaskStore, klucz tasks_local).
// Kontrakt powiadomien: kanal chatplus_tasks, uprawnienie
// POST_NOTIFICATIONS (Android 13+), harmonogram WorkManager,
// dokladne alarmy AlarmManager tylko za zgoda
// SCHEDULE_EXACT_ALARM; przypomnienie 60 min przed terminem.
// Nic nie wychodzi poza urzadzenie, sekrety odrzucane.

internal object TaskNotifications {
    const val CHANNEL_ID = "chatplus_tasks"
    const val PERMISSION = "android.permission.POST_NOTIFICATIONS"
    const val EXACT_ALARM_PERMISSION =
        "android.permission.SCHEDULE_EXACT_ALARM"
    const val DEFAULT_REMIND_MINUTES = 60L
}

internal fun taskDueLabel(task: LocalTask, language: String): String {
    val due = task.dueEpochMinute ?: return ""
    val at = LocalDateTime.ofEpochSecond(due * 60, 0,
        java.time.ZoneOffset.UTC)
    val now = LocalDateTime.now(java.time.ZoneOffset.UTC)
    val tag = when {
        at.isBefore(now) && !task.done ->
            " [" + tr(language, "karta.zadania.zalegle") + "]"
        at.toLocalDate() == now.toLocalDate() ->
            " [" + tr(language, "karta.zadania.dzis") + "]"
        else -> ""
    }
    return " (" + at.format(
        DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm")) + ")" + tag
}

@Composable
internal fun TasksCard(language: String, store: TaskStore) {
    val scope = rememberCoroutineScope()
    val tasks = store.tasks.collectAsState(
        initial = emptyList()).value
    var draft by remember { mutableStateOf("") }
    var dueDays by remember { mutableStateOf<Long?>(1L) }
    var priority by remember { mutableStateOf("normal") }
    var error by remember { mutableStateOf(false) }
    val active = tasks.filter { !it.done }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.zadania.tytul"),
                style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() })
            Text(tr(language, "karta.zadania.intro"))
            OutlinedTextField(
                value = draft,
                onValueChange = { draft = it },
                label = { Text(tr(language, "karta.zadania.nowe")) },
                modifier = Modifier.semantics {
                    contentDescription =
                        tr(language, "a11y.zadania")
                })
            A11yOutlinedButton(onClick = { dueDays = 1L }) {
                Text(tr(language, "karta.zadania.termin_jutro"))
            }
            A11yOutlinedButton(onClick = { dueDays = 7L }) {
                Text(tr(language, "karta.zadania.termin_tydzien"))
            }
            A11yOutlinedButton(onClick = { dueDays = null }) {
                Text(tr(language, "karta.zadania.termin_brak"))
            }
            A11yOutlinedButton(onClick = {
                priority = when (priority) {
                    "normal" -> "high"
                    "high" -> "low"
                    else -> "normal"
                }
            }) {
                Text(tr(language, "karta.zadania.priorytet",
                    "nazwa" to priority))
            }
            A11yButton(onClick = {
                scope.launch {
                    val due = dueDays?.let { days ->
                        LocalDateTime.now(java.time.ZoneOffset.UTC)
                            .plusDays(days).withHour(9).withMinute(0)
                            .toEpochSecond(
                                java.time.ZoneOffset.UTC) / 60
                    }
                    val ok = store.addTask(LocalTask(
                        id = "zadanie-" + System.currentTimeMillis(),
                        title = draft, dueEpochMinute = due,
                        priority = priority))
                    if (ok) draft = ""
                    error = !ok
                }
            }) { Text(tr(language, "karta.zadania.dodaj")) }
            if (error) {
                Text(tr(language, "karta.zadania.blad"))
            }
            Text(tr(language, "karta.zadania.lista",
                "liczba" to active.size),
                style = MaterialTheme.typography.titleSmall)
            if (tasks.isEmpty()) {
                Text(tr(language, "karta.zadania.pusta"))
            }
            tasks.forEach { task ->
                Text((if (task.done) "[x] " else "- ") + task.title +
                    taskDueLabel(task, language) +
                    " [" + task.priority + "]")
                A11yOutlinedButton(onClick = {
                    scope.launch {
                        if (task.done) store.reopenTask(task.id)
                        else store.completeTask(task.id)
                    }
                }) {
                    Text(tr(language, if (task.done)
                        "karta.zadania.cofnij"
                        else "karta.zadania.zrobione"))
                }
                A11yOutlinedButton(onClick = {
                    scope.launch {
                        store.deleteTask(task.id, "USUN")
                    }
                }) { Text(tr(language, "karta.zadania.usun")) }
            }
            Text(tr(language, "karta.zadania.powiadomienia"),
                style = MaterialTheme.typography.bodySmall)
            Text(tr(language, "karta.zadania.stopka"),
                style = MaterialTheme.typography.bodySmall)
        }
    }
}

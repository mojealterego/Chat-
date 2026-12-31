package pl.mojealterego.chatplus.gamebuilder

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.emptyPreferences
import androidx.datastore.preferences.core.floatPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.map
import java.io.IOException

// Trwaly zapis ustawien i sesji czatu (DataStore Preferences).
// Kontrakt zgodny z modelem chatcore/settings.py: jezyk pl/en,
// skala tekstu 0.85-1.50, tryb system/light/dark. Wartosci spoza
// zakresu przy odczycie wracaja do domyslnych (fail-closed),
// sekrety nigdy nie trafiaja do tego magazynu (sejf: Keystore).

internal data class AppSettings(
    val language: String = "pl",
    val textScale: Float = 1.0f,
    val themeMode: String = "system"
) {
    fun validated(): AppSettings = AppSettings(
        language = if (language == "en") "en" else "pl",
        textScale = textScale.coerceIn(0.85f, 1.50f),
        themeMode = if (themeMode in setOf("light", "dark")) {
            themeMode
        } else {
            "system"
        }
    )
}

internal data class ChatMessage(val role: String, val text: String)

internal interface SettingsStore {
    val settings: Flow<AppSettings>
    suspend fun update(transform: (AppSettings) -> AppSettings)
}

internal data class MemoryFact(
    val id: String, val text: String, val pinned: Boolean = false)

internal interface MemoryStore {
    val facts: Flow<List<MemoryFact>>
    val pendingFacts: Flow<List<MemoryFact>>
    suspend fun addFact(fact: MemoryFact, consent: Boolean): Boolean
    suspend fun proposeFact(fact: MemoryFact)
    suspend fun approveFact(id: String): Boolean
    suspend fun rejectFact(id: String): Boolean
    suspend fun editFact(id: String, text: String): Boolean
    suspend fun setFactPinned(id: String, pinned: Boolean): Boolean
    suspend fun deleteFact(id: String, confirm: String): Boolean
}

internal data class LocalTask(
    val id: String, val title: String,
    val dueEpochMinute: Long? = null,
    val priority: String = "normal",
    val recurrence: String = "none",
    val done: Boolean = false)

internal interface TaskStore {
    val tasks: Flow<List<LocalTask>>
    suspend fun addTask(task: LocalTask): Boolean
    suspend fun completeTask(id: String): Boolean
    suspend fun reopenTask(id: String): Boolean
    suspend fun deleteTask(id: String, confirm: String): Boolean
}

internal data class LocalNote(
    val id: String, val title: String, val body: String = "",
    val tags: List<String> = emptyList(),
    val pinned: Boolean = false)

internal interface NoteStore {
    val notes: Flow<List<LocalNote>>
    suspend fun addNote(note: LocalNote): Boolean
    suspend fun setNotePinned(id: String, pinned: Boolean): Boolean
    suspend fun deleteNote(id: String, confirm: String): Boolean
}

internal data class LocalEvent(
    val id: String, val title: String,
    val startEpochMinute: Long, val endEpochMinute: Long,
    val allDay: Boolean = false,
    val recurrence: String = "none")

internal interface EventStore {
    val events: Flow<List<LocalEvent>>
    suspend fun addEvent(event: LocalEvent): Boolean
    suspend fun deleteEvent(id: String, confirm: String): Boolean
}

internal interface ChatSessionStore {
    val history: Flow<List<ChatMessage>>
    suspend fun append(messages: List<ChatMessage>)
    suspend fun clear()
}

private val Context.chatPlusDataStore: DataStore<Preferences> by
    preferencesDataStore(name = "chatplus")

internal class DataStorePersistentStore(context: Context) :
    SettingsStore, ChatSessionStore, MemoryStore, TaskStore,
    NoteStore, EventStore {

    private val store = context.applicationContext.chatPlusDataStore

    override val settings: Flow<AppSettings> = store.data
        .catch { error ->
            if (error is IOException) emit(emptyPreferences())
            else throw error
        }
        .map { prefs ->
            AppSettings(
                language = prefs[KEY_LANGUAGE] ?: "pl",
                textScale = prefs[KEY_TEXT_SCALE] ?: 1.0f,
                themeMode = prefs[KEY_THEME] ?: "system"
            ).validated()
        }

    override suspend fun update(
        transform: (AppSettings) -> AppSettings
    ) {
        store.edit { prefs ->
            val current = AppSettings(
                language = prefs[KEY_LANGUAGE] ?: "pl",
                textScale = prefs[KEY_TEXT_SCALE] ?: 1.0f,
                themeMode = prefs[KEY_THEME] ?: "system"
            ).validated()
            val next = transform(current).validated()
            prefs[KEY_LANGUAGE] = next.language
            prefs[KEY_TEXT_SCALE] = next.textScale
            prefs[KEY_THEME] = next.themeMode
        }
    }

    override val history: Flow<List<ChatMessage>> = store.data
        .catch { error ->
            if (error is IOException) emit(emptyPreferences())
            else throw error
        }
        .map { prefs -> decodeHistory(prefs[KEY_HISTORY] ?: "") }

    override suspend fun append(messages: List<ChatMessage>) {
        if (messages.isEmpty()) return
        store.edit { prefs ->
            val current = decodeHistory(prefs[KEY_HISTORY] ?: "")
            val next = (current + messages).takeLast(MAX_MESSAGES)
            prefs[KEY_HISTORY] = encodeHistory(next)
        }
    }

    override val facts: Flow<List<MemoryFact>> = store.data
        .catch { error ->
            if (error is IOException) emit(emptyPreferences())
            else throw error
        }
        .map { prefs -> decodeFacts(prefs[KEY_FACTS] ?: "") }

    override val pendingFacts: Flow<List<MemoryFact>> = store.data
        .catch { error ->
            if (error is IOException) emit(emptyPreferences())
            else throw error
        }
        .map { prefs -> decodeFacts(prefs[KEY_PENDING] ?: "") }

    // Fakt trwaly tylko za zgoda uzytkownika (fail-closed),
    // odpowiednik chatcore/long_term_memory.py.
    override suspend fun addFact(
        fact: MemoryFact, consent: Boolean): Boolean {
        if (!consent || fact.text.isBlank()) return false
        store.edit { prefs ->
            val next = (decodeFacts(prefs[KEY_FACTS] ?: "") + fact)
                .takeLast(MAX_FACTS)
            prefs[KEY_FACTS] = encodeFacts(next)
        }
        return true
    }

    override suspend fun proposeFact(fact: MemoryFact) {
        if (fact.text.isBlank()) return
        store.edit { prefs ->
            val next = (decodeFacts(prefs[KEY_PENDING] ?: "") + fact)
                .takeLast(MAX_FACTS)
            prefs[KEY_PENDING] = encodeFacts(next)
        }
    }

    override suspend fun approveFact(id: String): Boolean {
        var done = false
        store.edit { prefs ->
            val pending = decodeFacts(prefs[KEY_PENDING] ?: "")
            val fact = pending.firstOrNull { it.id == id }
            if (fact != null) {
                prefs[KEY_PENDING] = encodeFacts(
                    pending.filterNot { it.id == id })
                prefs[KEY_FACTS] = encodeFacts(
                    (decodeFacts(prefs[KEY_FACTS] ?: "") + fact)
                        .takeLast(MAX_FACTS))
                done = true
            }
        }
        return done
    }

    override suspend fun rejectFact(id: String): Boolean {
        var done = false
        store.edit { prefs ->
            val pending = decodeFacts(prefs[KEY_PENDING] ?: "")
            done = pending.any { it.id == id }
            prefs[KEY_PENDING] = encodeFacts(
                pending.filterNot { it.id == id })
        }
        return done
    }

    override suspend fun editFact(id: String, text: String): Boolean {
        if (text.isBlank()) return false
        var done = false
        store.edit { prefs ->
            val facts = decodeFacts(prefs[KEY_FACTS] ?: "")
            done = facts.any { it.id == id }
            prefs[KEY_FACTS] = encodeFacts(facts.map {
                if (it.id == id) it.copy(text = text) else it })
        }
        return done
    }

    override suspend fun setFactPinned(
        id: String, pinned: Boolean): Boolean {
        var done = false
        store.edit { prefs ->
            val facts = decodeFacts(prefs[KEY_FACTS] ?: "")
            done = facts.any { it.id == id }
            prefs[KEY_FACTS] = encodeFacts(facts.map {
                if (it.id == id) it.copy(pinned = pinned) else it })
        }
        return done
    }

    override suspend fun deleteFact(
        id: String, confirm: String): Boolean {
        if (confirm != "USUN") return false
        var done = false
        store.edit { prefs ->
            val facts = decodeFacts(prefs[KEY_FACTS] ?: "")
            done = facts.any { it.id == id }
            prefs[KEY_FACTS] = encodeFacts(
                facts.filterNot { it.id == id })
        }
        return done
    }

    override val tasks: Flow<List<LocalTask>> = store.data
        .catch { error ->
            if (error is IOException) emit(emptyPreferences())
            else throw error
        }
        .map { prefs -> decodeTasks(prefs[KEY_TASKS] ?: "") }

    // Sekrety w tytule odrzucane fail-closed (tasks.py).
    override suspend fun addTask(task: LocalTask): Boolean {
        val title = task.title.trim()
        if (title.isEmpty() || title.length > 200 ||
            SECRET_PATTERN.containsMatchIn(title) ||
            task.priority !in setOf("low", "normal", "high")) {
            return false
        }
        store.edit { prefs ->
            val next = (decodeTasks(prefs[KEY_TASKS] ?: "") +
                task.copy(title = title)).takeLast(MAX_TASKS)
            prefs[KEY_TASKS] = encodeTasks(next)
        }
        return true
    }

    override suspend fun completeTask(id: String): Boolean =
        updateTask(id) { it.copy(done = true) }

    override suspend fun reopenTask(id: String): Boolean =
        updateTask(id) { it.copy(done = false) }

    private suspend fun updateTask(
        id: String, change: (LocalTask) -> LocalTask): Boolean {
        var done = false
        store.edit { prefs ->
            val tasks = decodeTasks(prefs[KEY_TASKS] ?: "")
            done = tasks.any { it.id == id }
            prefs[KEY_TASKS] = encodeTasks(tasks.map {
                if (it.id == id) change(it) else it })
        }
        return done
    }

    override suspend fun deleteTask(
        id: String, confirm: String): Boolean {
        if (confirm != "USUN") return false
        var done = false
        store.edit { prefs ->
            val tasks = decodeTasks(prefs[KEY_TASKS] ?: "")
            done = tasks.any { it.id == id }
            prefs[KEY_TASKS] = encodeTasks(
                tasks.filterNot { it.id == id })
        }
        return done
    }

    override val notes: Flow<List<LocalNote>> = store.data
        .catch { error ->
            if (error is IOException) emit(emptyPreferences())
            else throw error
        }
        .map { prefs -> decodeNotes(prefs[KEY_NOTES] ?: "") }

    // Sekrety w tytule/tresci odrzucane fail-closed (notes.py);
    // tagi normalizowane: male litery, bez #, unikalne.
    override suspend fun addNote(note: LocalNote): Boolean {
        val title = note.title.trim()
        if (title.isEmpty() || title.length > 200 ||
            note.body.length > 20000 ||
            SECRET_PATTERN.containsMatchIn(title) ||
            SECRET_PATTERN.containsMatchIn(note.body)) {
            return false
        }
        val tags = note.tags.map { raw ->
            raw.trim().removePrefix("#").lowercase()
                .replace(Regex("[^a-z0-9_-]+"), "-")
                .trim('-', '_').take(40).trim('-', '_')
        }.filter { it.isNotEmpty() }.distinct()
        if (tags.size > 20) return false
        store.edit { prefs ->
            val next = (decodeNotes(prefs[KEY_NOTES] ?: "") +
                note.copy(title = title, tags = tags))
                .takeLast(MAX_NOTES)
            prefs[KEY_NOTES] = encodeNotes(next)
        }
        return true
    }

    override suspend fun setNotePinned(
        id: String, pinned: Boolean): Boolean {
        var done = false
        store.edit { prefs ->
            val notes = decodeNotes(prefs[KEY_NOTES] ?: "")
            done = notes.any { it.id == id }
            prefs[KEY_NOTES] = encodeNotes(notes.map {
                if (it.id == id) it.copy(pinned = pinned) else it })
        }
        return done
    }

    override suspend fun deleteNote(
        id: String, confirm: String): Boolean {
        if (confirm != "USUN") return false
        var done = false
        store.edit { prefs ->
            val notes = decodeNotes(prefs[KEY_NOTES] ?: "")
            done = notes.any { it.id == id }
            prefs[KEY_NOTES] = encodeNotes(
                notes.filterNot { it.id == id })
        }
        return done
    }

    override val events: Flow<List<LocalEvent>> = store.data
        .catch { error ->
            if (error is IOException) emit(emptyPreferences())
            else throw error
        }
        .map { prefs -> decodeEvents(prefs[KEY_EVENTS] ?: "") }

    // Sekrety w tytule odrzucane fail-closed
    // (calendar_local.py); koniec po poczatku, powtarzalnosc
    // none/daily/weekly/monthly/yearly.
    override suspend fun addEvent(event: LocalEvent): Boolean {
        val title = event.title.trim()
        if (title.isEmpty() || title.length > 200 ||
            SECRET_PATTERN.containsMatchIn(title) ||
            event.endEpochMinute <= event.startEpochMinute ||
            event.recurrence !in setOf("none", "daily", "weekly",
                "monthly", "yearly")) {
            return false
        }
        store.edit { prefs ->
            val next = (decodeEvents(prefs[KEY_EVENTS] ?: "") +
                event.copy(title = title)).takeLast(MAX_EVENTS)
            prefs[KEY_EVENTS] = encodeEvents(next)
        }
        return true
    }

    override suspend fun deleteEvent(
        id: String, confirm: String): Boolean {
        if (confirm != "USUN") return false
        var done = false
        store.edit { prefs ->
            val events = decodeEvents(prefs[KEY_EVENTS] ?: "")
            done = events.any { it.id == id }
            prefs[KEY_EVENTS] = encodeEvents(
                events.filterNot { it.id == id })
        }
        return done
    }

    override suspend fun clear() {
        store.edit { prefs -> prefs.remove(KEY_HISTORY) }
    }

    companion object {
        internal const val MAX_MESSAGES = 200
        private val KEY_LANGUAGE = stringPreferencesKey("language")
        private val KEY_TEXT_SCALE = floatPreferencesKey("text_scale")
        private val KEY_THEME = stringPreferencesKey("theme_mode")
        private val KEY_HISTORY = stringPreferencesKey("chat_history")
        private val KEY_FACTS = stringPreferencesKey("memory_facts")
        private val KEY_PENDING =
            stringPreferencesKey("memory_pending")
        private val KEY_TASKS =
            stringPreferencesKey("tasks_local")
        private val KEY_NOTES =
            stringPreferencesKey("notes_local")
        private val KEY_EVENTS =
            stringPreferencesKey("calendar_local")
        internal const val MAX_EVENTS = 2000
        internal const val MAX_NOTES = 2000
        internal const val MAX_TASKS = 1000
        private val SECRET_PATTERN = Regex(
            "(api[_-]?key|haslo|password|token|secret)\\s*[:=]",
            RegexOption.IGNORE_CASE)

        internal fun encodeTasks(tasks: List<LocalTask>): String =
            tasks.joinToString("\u001E") { task ->
                listOf(escape(task.id), escape(task.title),
                    task.dueEpochMinute?.toString() ?: "",
                    task.priority, task.recurrence,
                    if (task.done) "1" else "0")
                    .joinToString("\u001F")
            }

        internal fun decodeTasks(raw: String): List<LocalTask> {
            if (raw.isEmpty()) return emptyList()
            return raw.split("\u001E").mapNotNull { record ->
                val parts = record.split("\u001F")
                if (parts.size != 6 || parts[1].isBlank()) null
                else LocalTask(
                    id = unescape(parts[0]),
                    title = unescape(parts[1]),
                    dueEpochMinute = parts[2].toLongOrNull(),
                    priority = parts[3], recurrence = parts[4],
                    done = parts[5] == "1")
            }.takeLast(MAX_TASKS)
        }
        internal fun encodeNotes(notes: List<LocalNote>): String =
            notes.joinToString("\u001E") { note ->
                listOf(escape(note.id), escape(note.title),
                    escape(note.body),
                    note.tags.joinToString(","),
                    if (note.pinned) "1" else "0")
                    .joinToString("\u001F")
            }

        internal fun decodeNotes(raw: String): List<LocalNote> {
            if (raw.isEmpty()) return emptyList()
            return raw.split("\u001E").mapNotNull { record ->
                val parts = record.split("\u001F")
                if (parts.size != 5 || parts[1].isBlank()) null
                else LocalNote(
                    id = unescape(parts[0]),
                    title = unescape(parts[1]),
                    body = unescape(parts[2]),
                    tags = parts[3].split(",")
                        .filter { it.isNotEmpty() },
                    pinned = parts[4] == "1")
            }.takeLast(MAX_NOTES)
        }

        internal fun encodeEvents(events: List<LocalEvent>): String =
            events.joinToString("\u001E") { event ->
                listOf(escape(event.id), escape(event.title),
                    event.startEpochMinute.toString(),
                    event.endEpochMinute.toString(),
                    if (event.allDay) "1" else "0",
                    event.recurrence)
                    .joinToString("\u001F")
            }

        internal fun decodeEvents(raw: String): List<LocalEvent> {
            if (raw.isEmpty()) return emptyList()
            return raw.split("\u001E").mapNotNull { record ->
                val parts = record.split("\u001F")
                val start = parts.getOrNull(2)?.toLongOrNull()
                val end = parts.getOrNull(3)?.toLongOrNull()
                if (parts.size != 6 || parts[1].isBlank() ||
                    start == null || end == null || end <= start) null
                else LocalEvent(
                    id = unescape(parts[0]),
                    title = unescape(parts[1]),
                    startEpochMinute = start,
                    endEpochMinute = end,
                    allDay = parts[4] == "1",
                    recurrence = parts[5])
            }.takeLast(MAX_EVENTS)
        }

        internal const val MAX_FACTS = 500

        internal fun encodeFacts(facts: List<MemoryFact>): String =
            facts.joinToString("\u001E") { fact ->
                escape(fact.id) + "\u001F" +
                    (if (fact.pinned) "1" else "0") + "\u001F" +
                    escape(fact.text)
            }

        internal fun decodeFacts(raw: String): List<MemoryFact> {
            if (raw.isEmpty()) return emptyList()
            return raw.split("\u001E").mapNotNull { record ->
                val parts = record.split("\u001F", limit = 3)
                if (parts.size != 3 || parts[2].isBlank()) null
                else MemoryFact(unescape(parts[0]),
                    unescape(parts[2]), parts[1] == "1")
            }.takeLast(MAX_FACTS)
        }

        // Kodek historii: rekordy rozdzielone U+001E, pola U+001F,
        // ucieczka odwrotnym ukosnikiem — bez zaleznosci JSON.
        internal fun encodeHistory(messages: List<ChatMessage>): String =
            messages.joinToString("\u001E") { message ->
                escape(message.role) + "\u001F" + escape(message.text)
            }

        internal fun decodeHistory(raw: String): List<ChatMessage> {
            if (raw.isEmpty()) return emptyList()
            return raw.split("\u001E").mapNotNull { record ->
                val parts = record.split("\u001F", limit = 2)
                if (parts.size != 2) {
                    null
                } else {
                    val role = unescape(parts[0])
                    if (role == "user" || role == "assistant") {
                        ChatMessage(role, unescape(parts[1]))
                    } else {
                        null
                    }
                }
            }.takeLast(MAX_MESSAGES)
        }

        private fun escape(value: String): String = value
            .replace("\\", "\\\\")
            .replace("\u001E", "\\R")
            .replace("\u001F", "\\F")

        private fun unescape(value: String): String {
            val out = StringBuilder(value.length)
            var i = 0
            while (i < value.length) {
                val c = value[i]
                if (c == '\\' && i + 1 < value.length) {
                    when (value[i + 1]) {
                        'R' -> { out.append('\u001E'); i += 2 }
                        'F' -> { out.append('\u001F'); i += 2 }
                        '\\' -> { out.append('\\'); i += 2 }
                        else -> { out.append(c); i += 1 }
                    }
                } else {
                    out.append(c); i += 1
                }
            }
            return out.toString()
        }
    }
}

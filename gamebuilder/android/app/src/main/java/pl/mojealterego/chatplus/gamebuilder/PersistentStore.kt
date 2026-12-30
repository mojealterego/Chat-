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

internal interface ChatSessionStore {
    val history: Flow<List<ChatMessage>>
    suspend fun append(messages: List<ChatMessage>)
    suspend fun clear()
}

private val Context.chatPlusDataStore: DataStore<Preferences> by
    preferencesDataStore(name = "chatplus")

internal class DataStorePersistentStore(context: Context) :
    SettingsStore, ChatSessionStore {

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

    override suspend fun clear() {
        store.edit { prefs -> prefs.remove(KEY_HISTORY) }
    }

    companion object {
        internal const val MAX_MESSAGES = 200
        private val KEY_LANGUAGE = stringPreferencesKey("language")
        private val KEY_TEXT_SCALE = floatPreferencesKey("text_scale")
        private val KEY_THEME = stringPreferencesKey("theme_mode")
        private val KEY_HISTORY = stringPreferencesKey("chat_history")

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

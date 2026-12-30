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
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import java.text.Normalizer

// Wyszukiwanie lokalne w projektach i czacie: indeks odwrocony
// w pamieci (odpowiednik chatcore/search_index.py), normalizacja
// bez znakow diakrytycznych, dopasowanie prefiksowe, ranking TF
// z premia za tytul, zapytania kompaktowe (filtr zrodla + limit).
// Sekrety nie trafiaja do indeksu (ProjectStore waliduje JSON IR).

internal data class SearchDoc(
    val source: String,
    val id: String,
    val title: String,
    val text: String
)

internal data class SearchHit(
    val source: String,
    val id: String,
    val title: String,
    val score: Int,
    val snippet: String
)

internal fun normalizeSearch(text: String): String {
    val plain = Normalizer.normalize(
        text.replace("ł", "l").replace("Ł", "L"),
        Normalizer.Form.NFKD
    ).replace(Regex("\\p{Mn}+"), "")
    return plain.lowercase()
}

internal fun searchTokens(text: String): List<String> =
    Regex("[a-z0-9]+").findAll(normalizeSearch(text))
        .map { it.value }.toList()

internal class LocalSearchIndex(docs: List<SearchDoc>) {
    private val docsByKey = docs.associateBy { "${it.source}:${it.id}" }
    private val postings = mutableMapOf<String, MutableMap<String, Int>>()
    private val titleTokens = mutableMapOf<String, Set<String>>()

    init {
        docsByKey.forEach { (key, doc) ->
            titleTokens[key] = searchTokens(doc.title).toSet()
            searchTokens(doc.title + " " + doc.text)
                .groupingBy { it }.eachCount()
                .forEach { (token, count) ->
                    postings.getOrPut(token) { mutableMapOf() }[key] = count
                }
        }
    }

    val size: Int get() = docsByKey.size

    fun search(
        query: String,
        source: String? = null,
        limit: Int = 20
    ): List<SearchHit> {
        val terms = searchTokens(query)
        if (terms.isEmpty() || limit <= 0) return emptyList()
        val scores = mutableMapOf<String, Int>()
        val matched = mutableMapOf<String, MutableSet<String>>()
        for (term in terms) {
            for ((token, posting) in postings) {
                if (!token.startsWith(term)) continue
                for ((key, count) in posting) {
                    val doc = docsByKey[key] ?: continue
                    if (source != null && doc.source != source) continue
                    scores[key] = (scores[key] ?: 0) + count
                    matched.getOrPut(key) { mutableSetOf() }.add(term)
                    if (titleTokens[key]?.any { it.startsWith(term) } == true) {
                        scores[key] = (scores[key] ?: 0) + 3
                    }
                }
            }
        }
        return scores.entries
            .filter { matched[it.key] == terms.toSet() }
            .map { (key, score) ->
                val doc = docsByKey.getValue(key)
                SearchHit(doc.source, doc.id, doc.title, score,
                    doc.text.take(120))
            }
            .sortedWith(compareByDescending<SearchHit> { it.score }
                .thenBy { it.source }.thenBy { it.id })
            .take(limit)
    }
}

@Composable
internal fun SearchCard(language: String, chatHistory: List<ChatMessage>) {
    val context = LocalContext.current
    val store = remember { FileProjectStore(context) }
    var query by remember { mutableStateOf("") }
    var source by remember { mutableStateOf("all") }
    val index = remember(chatHistory) {
        val docs = mutableListOf<SearchDoc>()
        for (kind in listOf("game", "app")) {
            store.list(kind).forEach { meta ->
                runCatching { store.load(kind, meta.id) }
                    .getOrNull()?.let { raw ->
                        docs.add(SearchDoc(kind, meta.id, meta.title, raw))
                    }
            }
        }
        chatHistory.forEachIndexed { i, message ->
            docs.add(SearchDoc("chat", "chat-$i", message.role,
                message.text))
        }
        LocalSearchIndex(docs)
    }
    val sources = listOf("all", "game", "app", "chat")
    val sourceLabels = mapOf(
        "all" to tr(language, "karta.szukaj.zrodlo_wszystkie"),
        "game" to tr(language, "karta.szukaj.zrodlo_game"),
        "app" to tr(language, "karta.szukaj.zrodlo_app"),
        "chat" to tr(language, "karta.szukaj.zrodlo_chat")
    )
    val hits = index.search(
        query, if (source == "all") null else source)
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.szukaj.tytul"),
                style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() })
            Text(tr(language, "karta.szukaj.intro",
                "liczba" to index.size))
            OutlinedTextField(
                value = query,
                onValueChange = { query = it },
                label = { Text(tr(language, "karta.szukaj.zapytanie")) },
                modifier = Modifier.semantics {
                    contentDescription =
                        tr(language, "a11y.szukaj")
                })
            ChoiceRow(
                language,
                tr(language, "karta.szukaj.zrodlo"),
                sources.map { sourceLabels.getValue(it) },
                sourceLabels.getValue(source)
            ) { label ->
                source = sources.first {
                    sourceLabels.getValue(it) == label
                }
            }
            if (query.isNotBlank()) {
                Text(tr(language, "karta.szukaj.wyniki",
                    "liczba" to hits.size))
                if (hits.isEmpty()) {
                    Text(tr(language, "karta.szukaj.brak"))
                }
                hits.forEach { hit ->
                    Text(
                        tr(language, "karta.szukaj.wynik",
                            "zrodlo" to hit.source,
                            "tytul" to hit.title,
                            "wynik" to hit.score),
                        style = MaterialTheme.typography.titleSmall)
                    if (hit.snippet.isNotBlank()) {
                        Text(hit.snippet,
                            style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
            Text(tr(language, "karta.szukaj.stopka"),
                style = MaterialTheme.typography.bodySmall)
        }
    }
}

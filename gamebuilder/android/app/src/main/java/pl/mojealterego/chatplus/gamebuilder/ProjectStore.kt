package pl.mojealterego.chatplus.gamebuilder

import android.content.Context
import org.json.JSONObject
import java.io.File
import java.security.MessageDigest
import java.text.Normalizer

// Trwaly magazyn projektow Game/App Buildera: pliki JSON IR w
// filesDir/projects/<kind>/<id>.json, zapis atomowy (tmp + rename),
// lista z metadanymi i SHA-256, wczytywanie fail-closed, usuwanie
// tylko z potwierdzeniem. Semantyka jak chatcore/project_store.py.
// Sekrety nigdy w projektach (sejf Keystore osobno).

internal data class ProjectMeta(
    val kind: String,
    val id: String,
    val title: String,
    val archetype: String,
    val sha256: String,
    val size: Int
)

internal interface ProjectStore {
    fun list(kind: String): List<ProjectMeta>
    fun save(kind: String, rawJson: String): ProjectMeta
    fun load(kind: String, id: String): String
    fun delete(kind: String, id: String, confirmed: Boolean)
}

internal class FileProjectStore(context: Context) : ProjectStore {
    private val root = File(context.filesDir, "projects")

    private fun dir(kind: String): File {
        require(kind == "game" || kind == "app") { "kind" }
        return File(root, kind)
    }

    private fun file(kind: String, id: String): File {
        require(ID.matches(id)) { "id" }
        return File(dir(kind), "$id.json")
    }

    override fun list(kind: String): List<ProjectMeta> {
        val folder = dir(kind)
        val files = folder.listFiles { f -> f.name.endsWith(".json") }
            ?: return emptyList()
        return files.sortedBy { it.name }.mapNotNull { f ->
            runCatching {
                val raw = f.readText(Charsets.UTF_8)
                meta(kind, f.name.removeSuffix(".json"), raw)
            }.getOrNull() // uszkodzony plik pomijany, nie awaria listy
        }
    }

    override fun save(kind: String, rawJson: String): ProjectMeta {
        val doc = validateIr(rawJson)
        val title = doc.getJSONObject("project").getString("title")
        val id = slugify(title)
        val target = file(kind, id)
        require(target.exists() || list(kind).size < MAX_PROJECTS) {
            "limit"
        }
        target.parentFile?.mkdirs()
        val tmp = File(target.parentFile, "$id.tmp")
        tmp.writeText(rawJson, Charsets.UTF_8)
        require(tmp.renameTo(target)) { "rename" }
        return meta(kind, id, rawJson)
    }

    override fun load(kind: String, id: String): String {
        val raw = file(kind, id).readText(Charsets.UTF_8)
        validateIr(raw)
        return raw
    }

    override fun delete(kind: String, id: String, confirmed: Boolean) {
        require(confirmed) { "potwierdzenie" }
        require(file(kind, id).delete()) { "delete" }
    }

    private fun meta(kind: String, id: String, raw: String): ProjectMeta {
        val project = validateIr(raw).getJSONObject("project")
        val bytes = raw.toByteArray(Charsets.UTF_8)
        val hash = MessageDigest.getInstance("SHA-256").digest(bytes)
            .joinToString("") { "%02x".format(it) }
        return ProjectMeta(
            kind = kind, id = id,
            title = project.getString("title"),
            archetype = project.optString("archetype"),
            sha256 = hash, size = bytes.size
        )
    }

    companion object {
        internal const val MAX_PROJECTS = 100
        internal const val MAX_BYTES = 2_000_000
        private val ID = Regex("^[a-z0-9][a-z0-9-]{0,63}$")
        private val SECRET_KEYS =
            setOf("password", "token", "secret", "api_key", "apikey")

        internal fun slugify(title: String): String {
            val plain = Normalizer.normalize(
                title.replace("ł", "l").replace("Ł", "L"),
                Normalizer.Form.NFKD)
                .replace(Regex("\\p{Mn}+"), "")
            val slug = plain.lowercase()
                .replace(Regex("[^a-z0-9]+"), "-")
                .trim('-').take(64).trim('-')
            return slug.ifEmpty { "projekt" }
        }

        internal fun validateIr(raw: String): JSONObject {
            require(raw.toByteArray(Charsets.UTF_8).size <= MAX_BYTES) {
                "rozmiar"
            }
            val doc = JSONObject(raw)
            require(doc.optString("ir_version") == "1.0") { "ir_version" }
            val project = doc.optJSONObject("project")
            require(project != null &&
                project.optString("title").isNotEmpty()) { "title" }
            checkNoSecrets(doc)
            return doc
        }

        private fun checkNoSecrets(node: Any?) {
            when (node) {
                is JSONObject -> node.keys().forEach { key ->
                    require(key.lowercase() !in SECRET_KEYS) { "sekret" }
                    checkNoSecrets(node.get(key))
                }
                is org.json.JSONArray ->
                    for (i in 0 until node.length()) {
                        checkNoSecrets(node.get(i))
                    }
            }
        }
    }
}

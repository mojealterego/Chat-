package pl.mojealterego.chatplus.gamebuilder

import org.json.JSONObject
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.security.MessageDigest
import java.util.zip.ZipEntry
import java.util.zip.ZipInputStream
import java.util.zip.ZipOutputStream

// Import/eksport projektow .oxg/.oxa przez Storage Access Framework
// (CreateDocument/OpenDocument w ProjectsCard.kt; bez uprawnien do
// plikow, uzytkownik wybiera miejsce). Paczka = ZIP z manifestem
// SHA-256 kazdego pliku; import fail-closed: weryfikacja manifestu
// i hashy PRZED zapisem do ProjectStore. Semantyka jak
// chatcore/package_io.py. Pelne paczki wydania (gamebuilder/oxg.py,
// appbuilder/package.py) tez przechodza import; eksport z aplikacji
// jest minimalny (JSON IR + manifest).

internal object PackageIo {
    const val MAX_PACKAGE_BYTES = 50_000_000
    const val MAX_ENTRIES = 500
    const val MIME = "application/octet-stream"

    fun extension(kind: String): String =
        if (kind == "game") ".oxg" else ".oxa"

    private fun manifestName(kind: String): String =
        if (kind == "game") "oxg-manifest.json" else "oxa-manifest.json"

    private fun entryName(kind: String): String =
        if (kind == "game") "game.json" else "app.json"

    private fun sha256(data: ByteArray): String =
        MessageDigest.getInstance("SHA-256").digest(data)
            .joinToString("") { "%02x".format(it) }

    fun exportPackage(kind: String, rawJson: String): ByteArray {
        val doc = FileProjectStore.validateIr(rawJson)
        val entry = entryName(kind)
        val entryBytes = rawJson.toByteArray(Charsets.UTF_8)
        val manifest = JSONObject()
            .put("format",
                if (kind == "game") "oxg-cartridge" else "oxa/1.0")
            .put("oxg_version", "1.0")
            .put("offline", true)
            .put("project", JSONObject()
                .put("title",
                    doc.getJSONObject("project").getString("title"))
                .put("archetype",
                    doc.getJSONObject("project").optString("archetype")))
            .put("files", JSONObject().put(entry, sha256(entryBytes)))
        val files = sortedMapOf(
            entry to entryBytes,
            manifestName(kind) to
                manifest.toString(2).toByteArray(Charsets.UTF_8))
        val out = ByteArrayOutputStream()
        ZipOutputStream(out).use { zip ->
            files.forEach { (name, bytes) ->
                val zipEntry = ZipEntry(name)
                zipEntry.time = 0L
                zip.putNextEntry(zipEntry)
                zip.write(bytes)
                zip.closeEntry()
            }
        }
        return out.toByteArray()
    }

    // Zwraca JSON IR projektu po weryfikacji; rzuca przy kazdej
    // niezgodnosci (nic nie zapisuje — zapis robi wolajacy).
    fun importPackage(kind: String, data: ByteArray): String {
        require(data.size <= MAX_PACKAGE_BYTES) { "rozmiar paczki" }
        val entries = LinkedHashMap<String, ByteArray>()
        ZipInputStream(ByteArrayInputStream(data)).use { zip ->
            var entry = zip.nextEntry
            while (entry != null) {
                val name = entry.name
                val parts = name.split("/")
                require(!name.startsWith("/") && !name.startsWith("\\") &&
                    ".." !in parts && ":" !in parts[0]) { "sciezka" }
                require(name !in entries) { "duplikat" }
                require(entries.size < MAX_ENTRIES) { "za duzo plikow" }
                entries[name] = zip.readBytes()
                entry = zip.nextEntry
            }
        }
        val manifestBytes = entries[manifestName(kind)]
            ?: throw IllegalArgumentException("brak manifestu")
        val manifest = JSONObject(
            manifestBytes.toString(Charsets.UTF_8))
        if (kind == "game") {
            require(manifest.optString("oxg_version")
                .startsWith("1.")) { "wersja .oxg" }
        } else {
            require(manifest.optString("format") == "oxa/1.0") {
                "format .oxa"
            }
        }
        val listed = manifest.optJSONObject("files")
            ?: throw IllegalArgumentException("manifest bez plikow")
        require(listed.has(entryName(kind))) { "manifest bez projektu" }
        listed.keys().forEach { name ->
            val bytes = entries[name]
                ?: throw IllegalArgumentException("brak pliku z manifestu")
            require(sha256(bytes) == listed.getString(name)) {
                "hash niezgodny: $name"
            }
        }
        entries.keys.forEach { name ->
            require(name == manifestName(kind) || listed.has(name)) {
                "plik spoza manifestu: $name"
            }
        }
        val raw = entries[entryName(kind)]
            ?.toString(Charsets.UTF_8)
            ?: throw IllegalArgumentException("brak pliku projektu")
        FileProjectStore.validateIr(raw)
        return raw
    }
}

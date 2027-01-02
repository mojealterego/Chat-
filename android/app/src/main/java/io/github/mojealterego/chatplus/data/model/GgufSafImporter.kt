package io.github.mojealterego.chatplus.data.model

import android.content.ContentResolver
import android.net.Uri
import java.io.File
import java.io.IOException
import java.nio.file.Files
import java.security.MessageDigest

class GgufSafImporter(
    private val resolver: ContentResolver,
    private val privateRoot: File,
    private val quotaBytes: Long
) {
    suspend fun import(
        source: Uri,
        relativePath: String,
        expectedSha256: String?,
        expectedSizeBytes: Long?
    ): File {
        require(relativePath.endsWith(".gguf", ignoreCase = true)) { "Only GGUF files can be imported." }
        require(relativePath.isNotBlank() && !relativePath.startsWith('/') &&
            relativePath.split('/').none { it.isBlank() || it == "." || it == ".." }) { "Unsafe import path." }
        require(expectedSha256 == null || expectedSha256.matches(Regex("[a-fA-F0-9]{64}"))) { "Invalid expected SHA-256." }
        val root = privateRoot.canonicalFile
        if (!root.exists() && !root.mkdirs()) throw IOException("Cannot create private model storage.")
        if (!root.isDirectory || Files.isSymbolicLink(root.toPath())) throw IOException("Private model root is unsafe.")
        val destination = File(root, relativePath).canonicalFile
        if (destination.parentFile?.canonicalFile?.let { root != it && !it.path.startsWith(root.path + File.separator) } != false) {
            throw IOException("Import path escapes private storage.")
        }
        val temporary = File(destination.parentFile, destination.name + ".import.part")
        destination.parentFile?.mkdirs()
        if (temporary.exists()) temporary.delete()
        var digest = MessageDigest.getInstance("SHA-256")
        var bytes = 0L
        resolver.openInputStream(source)?.use { input ->
            temporary.outputStream().use { output ->
                val buffer = ByteArray(256 * 1024)
                while (true) {
                    val read = input.read(buffer)
                    if (read < 0) break
                    bytes += read
                    if (bytes > quotaBytes || expectedSizeBytes != null && bytes > expectedSizeBytes) throw IOException("Model storage limit exceeded.")
                    digest.update(buffer, 0, read)
                    output.write(buffer, 0, read)
                }
            }
        } ?: throw IOException("SAF returned no readable stream.")
        if (bytes < 8L || expectedSizeBytes != null && bytes != expectedSizeBytes) throw IOException("GGUF size is invalid.")
        val hash = digest.digest().joinToString("") { "%02x".format(it) }
        if (expectedSha256 != null && !hash.equals(expectedSha256, ignoreCase = true)) {
            temporary.delete()
            throw IOException("GGUF SHA-256 mismatch.")
        }
        java.io.FileInputStream(temporary).use { input ->
            val magic = ByteArray(4)
            if (input.read(magic) != 4 || !magic.contentEquals(byteArrayOf(0x47, 0x47, 0x55, 0x46))) {
                temporary.delete()
                throw IOException("Invalid GGUF magic.")
            }
        }
        if (destination.exists() && !destination.delete()) throw IOException("Cannot replace existing model.")
        if (!temporary.renameTo(destination)) throw IOException("Atomic GGUF finalization failed.")
        return destination
    }
}

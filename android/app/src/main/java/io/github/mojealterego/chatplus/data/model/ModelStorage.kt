package io.github.mojealterego.chatplus.data.model

import android.content.Context
import io.github.mojealterego.chatplus.domain.model.HfRepoId
import java.io.File
import java.security.MessageDigest

object ModelStorage {
    fun root(context: Context): File =
        context.applicationContext.getExternalFilesDir("models")
            ?: File(context.applicationContext.filesDir, "models")

    fun repositoryDirectory(context: Context, repositoryId: String): File {
        require(HfRepoId.isValid(repositoryId))
        val digest = MessageDigest.getInstance("SHA-256")
            .digest(repositoryId.toByteArray(Charsets.UTF_8))
            .take(6)
            .joinToString("") { "%02x".format(it) }
        val safeName = repositoryId.replace('/', '_')
        return File(root(context), "$safeName-$digest")
    }

    fun installedFiles(context: Context): List<File> {
        val directory = root(context)
        if (!directory.exists()) return emptyList()
        return directory.walkTopDown()
            .filter { it.isFile && it.extension.equals("gguf", ignoreCase = true) }
            .sortedBy { it.name.lowercase() }
            .toList()
    }
}

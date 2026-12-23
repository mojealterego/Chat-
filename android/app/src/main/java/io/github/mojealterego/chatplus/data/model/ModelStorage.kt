package io.github.mojealterego.chatplus.data.model

import android.content.Context
import java.io.File

object ModelStorage {
    fun root(context: Context): File =
        context.applicationContext.getExternalFilesDir("models")
            ?: File(context.applicationContext.filesDir, "models")

    fun repositoryDirectory(context: Context, repositoryId: String): File {
        require(repositoryId.matches(Regex("^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$")))
        val directoryName = repositoryId.replace('/', '_')
        return File(root(context), directoryName)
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

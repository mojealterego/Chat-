package io.github.mojealterego.chatplus.data.model

import android.content.Context
import io.github.mojealterego.chatplus.domain.model.HfRepoId
import java.io.File
import java.io.IOException
import java.nio.file.Files
import java.nio.file.LinkOption
import java.security.MessageDigest

object ModelStorage {
    fun root(context: Context): File {
        val app = context.applicationContext
        val externalParent = app.getExternalFilesDir(null)
        val externalModels = app.getExternalFilesDir("models")
        if (externalParent != null && externalModels != null) {
            runCatching {
                if (!externalParent.exists() && !externalParent.mkdirs()) {
                    throw IOException("Cannot create the app-specific external files directory.")
                }
                if (Files.isSymbolicLink(externalParent.toPath()) ||
                    !Files.isDirectory(externalParent.toPath(), LinkOption.NOFOLLOW_LINKS)
                ) {
                    throw IOException("App-specific external files directory is not safe.")
                }
                ModelStorageSafety.ensureChildDirectory(externalModels, externalParent)
            }.getOrNull()?.let { return it }
        }

        val internalParent = app.filesDir
        return try {
            ModelStorageSafety.ensureChildDirectory(File(internalParent, "models"), internalParent)
        } catch (error: IOException) {
            throw IllegalStateException("No safe app-private model storage directory is available.", error)
        }
    }

    fun repositoryDirectory(context: Context, repositoryId: String): File {
        require(HfRepoId.isValid(repositoryId))
        val digest = MessageDigest.getInstance("SHA-256")
            .digest(repositoryId.toByteArray(Charsets.UTF_8))
            .take(6)
            .joinToString("") { "%02x".format(it) }
        val safeName = repositoryId.replace('/', '_')
        val rootDirectory = root(context)
        return try {
            ModelStorageSafety.ensureChildDirectory(
                File(rootDirectory, "$safeName-$digest"),
                rootDirectory
            )
        } catch (error: IOException) {
            throw IllegalStateException("The model repository directory is not safe to use.", error)
        }
    }

    fun installedFiles(context: Context): List<File> =
        root(context).walkTopDown()
            .filter { file ->
                Files.isRegularFile(file.toPath(), LinkOption.NOFOLLOW_LINKS) &&
                    file.extension.equals("gguf", ignoreCase = true)
            }
            .sortedBy { it.name.lowercase() }
            .toList()
}

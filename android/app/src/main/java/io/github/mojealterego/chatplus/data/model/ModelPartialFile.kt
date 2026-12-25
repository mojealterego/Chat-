package io.github.mojealterego.chatplus.data.model

import java.io.IOException
import java.io.OutputStream
import java.nio.channels.Channels
import java.nio.channels.FileChannel
import java.nio.file.LinkOption
import java.nio.file.NoSuchFileException
import java.nio.file.OpenOption
import java.nio.file.Files
import java.nio.file.StandardOpenOption
import java.security.MessageDigest

/**
 * Opens and inspects resumable download files without following symbolic links.
 */
object ModelPartialFile {
    /**
     * Keeps resumable bytes isolated by immutable model revision.
     * The destination remains shared so the final installed filename is stable.
     */
    @Throws(IOException::class)
    fun forRevision(destination: java.io.File, resolvedRevision: String): java.io.File {
        if (!resolvedRevision.matches(Regex("(?i)^[a-f0-9]{40,64}$"))) {
            throw IOException("Model partial requires a pinned full commit SHA.")
        }
        val parent = destination.parentFile
            ?: throw IOException("Model destination has no parent directory.")
        val destinationScope = MessageDigest.getInstance("SHA-256")
            .digest(destination.name.toByteArray(Charsets.UTF_8))
            .take(8)
            .joinToString("") { "%02x".format(it) }
        val identity = destination.name + "\u0000" + resolvedRevision.lowercase()
        val revisionDigest = MessageDigest.getInstance("SHA-256")
            .digest(identity.toByteArray(Charsets.UTF_8))
            .take(12)
            .joinToString("") { "%02x".format(it) }
        return java.io.File(parent, ".chatplus-$destinationScope-$revisionDigest.part")
    }

    /**
     * Best-effort cleanup after a successful install. WorkManager's destination-keyed
     * unique work serializes writers for this destination, so no other revision worker
     * for the same target can be using these abandoned partials at the same time.
     */
    fun deleteStalePartials(destination: java.io.File) {
        val parent = destination.parentFile ?: return
        val legacyPartial = java.io.File(parent, destination.name + ".part")
        runCatching { Files.deleteIfExists(legacyPartial.toPath()) }
        val destinationScope = MessageDigest.getInstance("SHA-256")
            .digest(destination.name.toByteArray(Charsets.UTF_8))
            .take(8)
            .joinToString("") { "%02x".format(it) }
        val partialPrefix = ".chatplus-$destinationScope-"
        parent.listFiles()
            ?.asSequence()
            ?.filter { it.name.startsWith(partialPrefix) && it.name.endsWith(".part") }
            ?.forEach { candidate ->
                runCatching { Files.deleteIfExists(candidate.toPath()) }
            }
    }

    @Throws(IOException::class)
    fun sizeOrZero(file: java.io.File): Long {
        val path = file.toPath()
        if (!Files.exists(path, LinkOption.NOFOLLOW_LINKS)) return 0L
        if (!Files.isRegularFile(path, LinkOption.NOFOLLOW_LINKS)) {
            throw IOException("Model partial path is not a regular non-symlink file.")
        }
        return try {
            FileChannel.open(
                path,
                setOf<OpenOption>(StandardOpenOption.READ, LinkOption.NOFOLLOW_LINKS)
            ).use { it.size() }
        } catch (_: NoSuchFileException) {
            0L
        }
    }

    @Throws(IOException::class)
    fun openForWrite(
        file: java.io.File,
        append: Boolean,
        expectedExistingBytes: Long
    ): OutputStream {
        if (expectedExistingBytes < 0L) {
            throw IOException("Expected partial file size cannot be negative.")
        }
        val path = file.toPath()
        val existsWithoutFollowingLinks = Files.exists(path, LinkOption.NOFOLLOW_LINKS)
        if (existsWithoutFollowingLinks && !Files.isRegularFile(path, LinkOption.NOFOLLOW_LINKS)) {
            throw IOException("Model partial path must be a regular non-symlink file.")
        }
        val options = mutableSetOf<OpenOption>(
            StandardOpenOption.WRITE,
            LinkOption.NOFOLLOW_LINKS
        )
        if (append) {
            if (!existsWithoutFollowingLinks) {
                throw IOException("Cannot resume a missing model partial.")
            }
            options.add(StandardOpenOption.APPEND)
        } else {
            options.add(StandardOpenOption.CREATE)
            options.add(StandardOpenOption.TRUNCATE_EXISTING)
        }

        val channel = FileChannel.open(path, options)
        if (append && channel.size() != expectedExistingBytes) {
            channel.close()
            throw IOException("Model partial changed before the resumed write.")
        }
        return Channels.newOutputStream(channel)
    }
}

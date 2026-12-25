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

/**
 * Opens and inspects resumable download files without following symbolic links.
 */
object ModelPartialFile {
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
        val options = mutableSetOf<OpenOption>(
            StandardOpenOption.WRITE,
            LinkOption.NOFOLLOW_LINKS
        )
        if (append) {
            if (!Files.isRegularFile(path, LinkOption.NOFOLLOW_LINKS)) {
                throw IOException("Cannot resume a missing or non-regular model partial.")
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

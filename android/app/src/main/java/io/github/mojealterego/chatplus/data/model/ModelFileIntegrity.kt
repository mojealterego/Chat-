package io.github.mojealterego.chatplus.data.model

import java.io.File
import java.io.IOException
import java.nio.ByteBuffer
import java.nio.channels.FileChannel
import java.nio.file.Files
import java.nio.file.LinkOption
import java.nio.file.OpenOption
import java.nio.file.StandardOpenOption
import java.security.MessageDigest

/**
 * Computes file hashes without following symbolic links or accepting special files.
 */
object ModelFileIntegrity {
    @Throws(IOException::class)
    fun sha256(file: File): String {
        val path = file.toPath()
        if (!Files.isRegularFile(path, LinkOption.NOFOLLOW_LINKS)) {
            throw IOException("Model hash input must be a regular non-symlink file.")
        }

        val digest = MessageDigest.getInstance("SHA-256")
        val options = setOf<OpenOption>(StandardOpenOption.READ, LinkOption.NOFOLLOW_LINKS)
        FileChannel.open(path, options).use { channel ->
            val buffer = ByteBuffer.allocate(BUFFER_SIZE)
            while (true) {
                buffer.clear()
                val count = channel.read(buffer)
                if (count < 0) break
                if (count == 0) continue
                buffer.flip()
                digest.update(buffer)
            }
        }
        return digest.digest().joinToString("") { "%02x".format(it) }
    }

    private const val BUFFER_SIZE = 256 * 1024
}

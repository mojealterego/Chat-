package io.github.mojealterego.chatplus.data.model

import java.io.File
import java.io.IOException
import java.nio.file.AtomicMoveNotSupportedException
import java.nio.file.FileAlreadyExistsException
import java.nio.file.Files
import java.nio.file.LinkOption
import java.nio.file.StandardCopyOption

/**
 * Installs a fully verified model without deleting the current destination first.
 *
 * The source and destination must share a parent directory so the rename remains
 * on one filesystem. A symlink or non-regular partial file is never installed.
 */
object ModelFileFinalizer {
    @Throws(IOException::class)
    fun replaceVerifiedPartial(partial: File, destination: File) {
        val source = partial.toPath().toAbsolutePath().normalize()
        val target = destination.toPath().toAbsolutePath().normalize()
        val sourceParent = source.parent
            ?: throw IOException("Model partial file has no parent directory.")
        if (sourceParent != target.parent) {
            throw IOException("Model replacement must stay within one directory.")
        }
        if (!Files.isRegularFile(source, LinkOption.NOFOLLOW_LINKS)) {
            throw IOException("Verified model partial must be a regular non-symlink file.")
        }

        try {
            Files.move(
                source,
                target,
                StandardCopyOption.ATOMIC_MOVE,
                StandardCopyOption.REPLACE_EXISTING
            )
        } catch (_: AtomicMoveNotSupportedException) {
            Files.move(source, target, StandardCopyOption.REPLACE_EXISTING)
        } catch (_: FileAlreadyExistsException) {
            Files.move(source, target, StandardCopyOption.REPLACE_EXISTING)
        }
    }
}

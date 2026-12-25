package io.github.mojealterego.chatplus.data.model

import java.io.File
import java.io.IOException
import java.nio.file.Files
import java.nio.file.LinkOption
import java.nio.file.DirectoryStream
import java.nio.file.Path

/**
 * Resolves model storage paths without trusting symbolic links in attacker-controlled
 * model names or pre-existing app storage entries.
 */
object ModelStorageSafety {
    @Throws(IOException::class)
    fun ensureChildDirectory(directory: File, expectedParent: File): File {
        val parentPath = expectedParent.toPath().toAbsolutePath().normalize()
        if (Files.isSymbolicLink(parentPath) ||
            !Files.isDirectory(parentPath, LinkOption.NOFOLLOW_LINKS)
        ) {
            throw IOException("Model storage parent is not a regular directory.")
        }

        val directoryPath = directory.toPath().toAbsolutePath().normalize()
        if (directoryPath.parent != parentPath) {
            throw IOException("Model storage directory must be a direct child of its parent.")
        }
        if (Files.isSymbolicLink(directoryPath)) {
            throw IOException("Model storage directory cannot be a symbolic link.")
        }
        if (!Files.exists(directoryPath, LinkOption.NOFOLLOW_LINKS)) {
            try {
                Files.createDirectory(directoryPath)
            } catch (_: java.nio.file.FileAlreadyExistsException) {
                // A concurrent creator may have completed the directory.
            }
        }
        if (Files.isSymbolicLink(directoryPath) ||
            !Files.isDirectory(directoryPath, LinkOption.NOFOLLOW_LINKS)
        ) {
            throw IOException("Model storage path is not a regular directory.")
        }

        val canonical = directory.canonicalFile
        if (canonical.parentFile != expectedParent.canonicalFile) {
            throw IOException("Model storage directory escaped its expected parent.")
        }
        return canonical
    }

    @Throws(IOException::class)
    fun resolveDestination(repositoryDirectory: File, relativePath: String): File {
        if (relativePath.isBlank() || relativePath.length > MAX_PATH_LENGTH ||
            relativePath.startsWith('/') || relativePath.contains('\\') ||
            relativePath.contains('%') ||
            relativePath.any { it.code < 0x20 || it.code == 0x7f } ||
            !relativePath.endsWith(".gguf", ignoreCase = true)
        ) {
            throw IOException("Unsafe model destination path.")
        }

        val root = repositoryDirectory.toPath().toAbsolutePath().normalize()
        if (Files.isSymbolicLink(root) ||
            !Files.isDirectory(root, LinkOption.NOFOLLOW_LINKS)
        ) {
            throw IOException("Model repository storage is not a regular directory.")
        }

        val segments = relativePath.split('/')
        if (segments.any { segment ->
                segment.isBlank() || segment == "." || segment == ".." ||
                    segment.toByteArray(Charsets.UTF_8).size > MAX_SEGMENT_BYTES
            }
        ) {
            throw IOException("Model destination contains an invalid path segment.")
        }

        var candidate = repositoryDirectory
        segments.forEachIndexed { index, segment ->
            candidate = File(candidate, segment)
            val path = candidate.toPath()
            if (Files.isSymbolicLink(path)) {
                throw IOException("Model destination cannot contain symbolic links.")
            }
            if (Files.exists(path, LinkOption.NOFOLLOW_LINKS)) {
                val validType = if (index == segments.lastIndex) {
                    Files.isRegularFile(path, LinkOption.NOFOLLOW_LINKS)
                } else {
                    Files.isDirectory(path, LinkOption.NOFOLLOW_LINKS)
                }
                if (!validType) {
                    throw IOException("Model destination contains a non-directory parent or non-regular file.")
                }
            }
        }

        val canonical = candidate.canonicalFile
        val canonicalRoot = repositoryDirectory.canonicalFile.toPath()
        val canonicalTarget = canonical.toPath()
        if (canonicalTarget == canonicalRoot || !canonicalTarget.startsWith(canonicalRoot)) {
            throw IOException("Model destination escaped its repository directory.")
        }
        return canonical
    }

    /**
     * Enumerates regular files without recursing into symbolic-link directories.
     * Results are confined to the validated root and sorted by normalized relative path.
     */
    @Throws(IOException::class)
    fun listRegularFiles(rootDirectory: File, extension: String): List<File> {
        val root = rootDirectory.toPath().toAbsolutePath().normalize()
        if (extension.isBlank() || extension.startsWith('.')) {
            throw IOException("A plain file extension is required.")
        }
        if (Files.isSymbolicLink(root) ||
            !Files.isDirectory(root, LinkOption.NOFOLLOW_LINKS)
        ) {
            throw IOException("Model storage root is not a regular directory.")
        }

        val canonicalRoot = rootDirectory.canonicalFile.toPath()
        val results = ArrayList<File>()

        fun visit(directory: Path) {
            if (Files.isSymbolicLink(directory) ||
                !Files.isDirectory(directory, LinkOption.NOFOLLOW_LINKS)
            ) {
                return
            }
            val canonicalDirectory = directory.toFile().canonicalFile.toPath()
            if (!canonicalDirectory.startsWith(canonicalRoot)) {
                throw IOException("Model storage traversal escaped its root directory.")
            }

            val stream: DirectoryStream<Path> = Files.newDirectoryStream(directory)
            stream.use { entries ->
                for (entry in entries) {
                    if (Files.isSymbolicLink(entry)) continue
                    when {
                        Files.isDirectory(entry, LinkOption.NOFOLLOW_LINKS) -> visit(entry)
                        Files.isRegularFile(entry, LinkOption.NOFOLLOW_LINKS) &&
                            entry.fileName.toString().endsWith(".$extension", ignoreCase = true) -> {
                            val canonicalFile = entry.toFile().canonicalFile.toPath()
                            if (!canonicalFile.startsWith(canonicalRoot)) {
                                throw IOException("Model file escaped its storage root.")
                            }
                            results.add(canonicalFile.toFile())
                        }
                    }
                }
            }
        }

        visit(root)
        return results.sortedBy {
            canonicalRoot.relativize(it.toPath()).toString().replace(File.separatorChar, '/').lowercase()
        }
    }

    private const val MAX_PATH_LENGTH = 4096
    private const val MAX_SEGMENT_BYTES = 255
}

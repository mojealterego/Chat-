package io.github.mojealterego.chatplus.domain.model

object ModelDownloadRequestPolicy {
    private val commitShaPattern = Regex("^[a-f0-9]{40,64}$", RegexOption.IGNORE_CASE)
    private val sha256Pattern = Regex("^[a-f0-9]{64}$", RegexOption.IGNORE_CASE)

    fun revisionTag(resolvedRevision: String): String {
        require(commitShaPattern.matches(resolvedRevision)) {
            "Revision tag requires a pinned full commit SHA."
        }
        return "chatplus-revision:${resolvedRevision.lowercase()}"
    }

    fun validationError(
        repositoryId: String,
        resolvedRevision: String,
        modelPath: String,
        expectedSizeBytes: Long,
        expectedSha256: String?
    ): String? {
        if (!HfRepoId.isValid(repositoryId)) {
            return "Invalid Hugging Face repository ID."
        }
        if (!commitShaPattern.matches(resolvedRevision)) {
            return "Model revision must be a pinned full commit SHA."
        }
        if (modelPath.isBlank() || modelPath.length > MAX_PATH_LENGTH ||
            modelPath.startsWith('/') || modelPath.contains('\\') || modelPath.contains('%') ||
            modelPath.any { it.code < 0x20 || it.code == 0x7f } ||
            !modelPath.endsWith(".gguf", ignoreCase = true)
        ) {
            return "Unsafe or unsupported GGUF model path."
        }

        val segments = modelPath.split('/')
        if (segments.any { segment ->
                segment.isBlank() || segment == "." || segment == ".." ||
                    segment.toByteArray(Charsets.UTF_8).size > MAX_SEGMENT_BYTES
            }
        ) {
            return "GGUF model path contains an invalid or oversized segment."
        }
        if (expectedSizeBytes != UNKNOWN_SIZE && expectedSizeBytes <= 0L) {
            return "GGUF model size must be positive when provided."
        }
        if (!expectedSha256.isNullOrBlank() && !sha256Pattern.matches(expectedSha256)) {
            return "Hub SHA-256 metadata must contain exactly 64 hexadecimal characters."
        }
        return null
    }

    private const val UNKNOWN_SIZE = -1L
    private const val MAX_PATH_LENGTH = 4096
    private const val MAX_SEGMENT_BYTES = 255
}

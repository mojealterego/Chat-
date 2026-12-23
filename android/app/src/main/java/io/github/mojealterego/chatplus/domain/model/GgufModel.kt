package io.github.mojealterego.chatplus.domain.model

private val REPO_ID_PATTERN = Regex("^[A-Za-z0-9][A-Za-z0-9._-]{0,95}/[A-Za-z0-9][A-Za-z0-9._-]{0,95}$")
private val SHA256_PATTERN = Regex("^[a-fA-F0-9]{64}$")
private val QUANTIZATION_PATTERN = Regex("(?i)(IQ\\d_[A-Z0-9_]+|Q\\d_K_[A-Z]+|Q\\d_[0-9]+|Q\\d_[A-Z]+|BF16|F16|F32)")

object HfRepoId {
    fun isValid(value: String): Boolean =
        value.length <= 193 && REPO_ID_PATTERN.matches(value) &&
            !value.contains("..") && !value.contains("//")
}

data class GgufFile(
    val path: String,
    val sizeBytes: Long,
    val sha256: String?,
    val quantization: String
) {
    val fileName: String get() = path.substringAfterLast('/')

    init {
        require(path.isNotBlank() && !path.startsWith('/'))
        require(path.split('/').none { it.isBlank() || it == "." || it == ".." })
        require(path.endsWith(".gguf", ignoreCase = true))
        require(sizeBytes >= -1L)
        require(sha256 == null || SHA256_PATTERN.matches(sha256))
    }

    companion object {
        fun fromHub(path: String, sizeBytes: Long, sha256: String?): GgufFile {
            val name = path.substringAfterLast('/')
            val quantization = QUANTIZATION_PATTERN.find(name)?.value?.uppercase() ?: "UNKNOWN"
            return GgufFile(path, sizeBytes, sha256?.lowercase(), quantization)
        }
    }
}

object ModelSizeFormatter {
    fun format(bytes: Long): String {
        if (bytes < 0L) return "Unknown size"
        if (bytes < 1024L) return "$bytes B"
        val units = arrayOf("KB", "MB", "GB", "TB")
        var value = bytes.toDouble()
        var unit = -1
        do {
            value /= 1024.0
            unit += 1
        } while (value >= 1024.0 && unit < units.lastIndex)
        return "%.2f %s".format(java.util.Locale.ROOT, value, units[unit])
    }
}

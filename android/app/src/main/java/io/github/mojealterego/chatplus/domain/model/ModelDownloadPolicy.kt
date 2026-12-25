package io.github.mojealterego.chatplus.domain.model

sealed interface ResumeDecision {
    data class Append(
        val offsetBytes: Long,
        val responseBytes: Long? = null,
        val totalBytes: Long? = null
    ) : ResumeDecision
    data object Restart : ResumeDecision
    data class Reject(val reason: String) : ResumeDecision
}

object ModelDownloadPolicy {
    private val sha256Pattern = Regex("^[a-f0-9]{64}$", RegexOption.IGNORE_CASE)
    private val contentRangePattern = Regex(
        "^bytes ([0-9]+)-([0-9]+)/([0-9]+|\\*)$",
        RegexOption.IGNORE_CASE
    )

    fun decideResume(existingBytes: Long, statusCode: Int, contentRange: String?): ResumeDecision {
        if (existingBytes < 0L) return ResumeDecision.Reject("Existing byte count cannot be negative.")
        return when {
            existingBytes > 0L && statusCode == 200 -> ResumeDecision.Restart
            statusCode == 200 -> ResumeDecision.Append(0L)
            statusCode == 206 -> validatePartialContentRange(existingBytes, contentRange)
            statusCode == 416 -> ResumeDecision.Reject("The server rejected the requested byte range.")
            else -> ResumeDecision.Reject("Unexpected HTTP status for a model download.")
        }
    }

    private fun validatePartialContentRange(existingBytes: Long, contentRange: String?): ResumeDecision {
        val match = contentRangePattern.matchEntire(contentRange.orEmpty())
            ?: return ResumeDecision.Reject("Partial response has a malformed Content-Range header.")
        val start = match.groupValues[1].toLongOrNull()
            ?: return ResumeDecision.Reject("Partial response has an invalid range start.")
        val end = match.groupValues[2].toLongOrNull()
            ?: return ResumeDecision.Reject("Partial response has an invalid range end.")
        val totalText = match.groupValues[3]
        val total = if (totalText == "*") null else totalText.toLongOrNull()
            ?: return ResumeDecision.Reject("Partial response has an invalid range total.")

        if (start != existingBytes) {
            return ResumeDecision.Reject("Partial response does not start at the requested offset.")
        }
        if (end < start) {
            return ResumeDecision.Reject("Partial response range end precedes its start.")
        }
        if (total != null && (total <= 0L || end >= total)) {
            return ResumeDecision.Reject("Partial response range exceeds the declared resource size.")
        }
        val responseBytes = try {
            Math.addExact(Math.subtractExact(end, start), 1L)
        } catch (_: ArithmeticException) {
            return ResumeDecision.Reject("Partial response byte range overflows a signed 64-bit length.")
        }
        return ResumeDecision.Append(existingBytes, responseBytes, total)
    }

    fun hasEnoughStorage(availableBytes: Long, expectedBytes: Long, partialBytes: Long): Boolean {
        if (availableBytes < 0L || expectedBytes < 0L || partialBytes < 0L) return false
        if (expectedBytes == 0L) return true
        if (partialBytes > expectedBytes) return false
        return availableBytes >= expectedBytes - partialBytes
    }

    fun isExpectedSize(expectedBytes: Long, actualBytes: Long): Boolean =
        expectedBytes <= 0L || expectedBytes == actualBytes

    /**
     * Checks the next stream chunk before it is written to disk.
     * A null total means the server did not provide a trustworthy total size.
     */
    fun canWriteChunk(
        currentBytes: Long,
        chunkBytes: Long,
        totalBytes: Long?,
        availableBytes: Long
    ): Boolean {
        if (currentBytes < 0L || chunkBytes <= 0L || availableBytes < 0L) return false
        if (totalBytes != null && totalBytes <= 0L) return false
        if (availableBytes < chunkBytes) return false
        val updatedBytes = try {
            Math.addExact(currentBytes, chunkBytes)
        } catch (_: ArithmeticException) {
            return false
        }
        return totalBytes == null || updatedBytes <= totalBytes
    }

    /**
     * Requires at least one trustworthy completion boundary before a stream can be installed.
     * A 200 response may use Content-Length when Hub metadata is absent; a 206 response
     * needs a known total because a partial range is not proof of end-of-file.
     */
    fun hasReliableCompletionBoundary(
        expectedSizeBytes: Long,
        hasExpectedSha256: Boolean,
        isPartialResponse: Boolean,
        declaredTotalBytes: Long?,
        responseContentLength: Long
    ): Boolean {
        if (expectedSizeBytes > 0L || hasExpectedSha256) return true
        return if (isPartialResponse) {
            declaredTotalBytes != null && declaredTotalBytes > 0L
        } else {
            responseContentLength >= 0L
        }
    }

    /**
     * Existing models may be reused only when content identity is proven by a Hub SHA-256.
     * Size alone is not a revision identity and must never suppress a requested download.
     */
    fun canReuseInstalledModel(
        isRegularFile: Boolean,
        expectedSizeBytes: Long,
        actualSizeBytes: Long,
        expectedSha256: String?,
        actualSha256: String?
    ): Boolean {
        if (!isRegularFile || actualSizeBytes <= 0L) return false
        if (expectedSizeBytes != -1L && expectedSizeBytes <= 0L) return false
        if (expectedSizeBytes > 0L && actualSizeBytes != expectedSizeBytes) return false
        if (expectedSha256.isNullOrBlank() || actualSha256.isNullOrBlank()) return false
        if (!sha256Pattern.matches(expectedSha256) || !sha256Pattern.matches(actualSha256)) return false
        return expectedSha256.equals(actualSha256, ignoreCase = true)
    }
}

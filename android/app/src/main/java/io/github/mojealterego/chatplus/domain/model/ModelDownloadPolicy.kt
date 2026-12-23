package io.github.mojealterego.chatplus.domain.model

sealed interface ResumeDecision {
    data class Append(val offsetBytes: Long) : ResumeDecision
    data object Restart : ResumeDecision
    data class Reject(val reason: String) : ResumeDecision
}

object ModelDownloadPolicy {
    fun decideResume(existingBytes: Long, statusCode: Int, contentRange: String?): ResumeDecision {
        if (existingBytes < 0L) return ResumeDecision.Reject("Existing byte count cannot be negative.")
        return when {
            existingBytes > 0L && statusCode == 200 -> ResumeDecision.Restart
            statusCode == 200 -> ResumeDecision.Append(0L)
            statusCode == 206 && contentRange.orEmpty().startsWith("bytes $existingBytes-") ->
                ResumeDecision.Append(existingBytes)
            statusCode == 206 -> ResumeDecision.Reject("Partial response does not start at the requested offset.")
            statusCode == 416 -> ResumeDecision.Reject("The server rejected the requested byte range.")
            else -> ResumeDecision.Reject("Unexpected HTTP status for a model download.")
        }
    }

    fun hasEnoughStorage(availableBytes: Long, expectedBytes: Long, partialBytes: Long): Boolean {
        if (availableBytes < 0L || expectedBytes < 0L || partialBytes < 0L) return false
        if (expectedBytes == 0L) return true
        if (partialBytes > expectedBytes) return false
        return availableBytes >= expectedBytes - partialBytes
    }

    fun isExpectedSize(expectedBytes: Long, actualBytes: Long): Boolean =
        expectedBytes <= 0L || expectedBytes == actualBytes
}

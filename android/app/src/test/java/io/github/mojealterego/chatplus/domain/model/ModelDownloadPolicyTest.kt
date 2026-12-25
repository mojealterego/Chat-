package io.github.mojealterego.chatplus.domain.model

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class ModelDownloadPolicyTest {
    @Test
    fun returnsExactPartialResponseAndResourceLengths() {
        assertEquals(
            ResumeDecision.Append(4096L, 4096L, 8192L),
            ModelDownloadPolicy.decideResume(4096L, 206, "bytes 4096-8191/8192")
        )
        assertEquals(
            ResumeDecision.Append(4096L, 4096L, null),
            ModelDownloadPolicy.decideResume(4096L, 206, "bytes 4096-8191/*")
        )
        assertEquals(
            ResumeDecision.Append(4096L, 4096L, 8192L),
            ModelDownloadPolicy.decideResume(4096L, 206, "Bytes 4096-8191/8192")
        )
    }

    @Test
    fun restartsWhenServerIgnoresRange() {
        assertEquals(
            ResumeDecision.Restart,
            ModelDownloadPolicy.decideResume(4096L, 200, null)
        )
    }

    @Test
    fun acceptsNormalFullResponseFromZeroOffset() {
        assertEquals(
            ResumeDecision.Append(0L),
            ModelDownloadPolicy.decideResume(0L, 200, null)
        )
    }

    @Test
    fun rejectsMalformedOrImpossibleContentRanges() {
        val invalidRanges = listOf(
            "bytes 4096-8191/8192extra",
            "bytes 4096-8191/8191",
            "bytes 4096-4095/8192",
            "bytes 4096-9223372036854775808/9223372036854775809",
            "bytes 4096 -8191/8192",
            "bytes 4096-8191",
            "bytes 0-9223372036854775807/*"
        )
        invalidRanges.forEach { range ->
            assertTrue(
                "Expected rejection for Content-Range: $range",
                ModelDownloadPolicy.decideResume(
                    if (range.startsWith("bytes 0-")) 0L else 4096L,
                    206,
                    range
                ) is ResumeDecision.Reject
            )
        }
    }

    @Test
    fun rejectsMismatchedRangeAndUnexpectedStatus() {
        assertTrue(ModelDownloadPolicy.decideResume(4096L, 206, "bytes 0-8191/8192") is ResumeDecision.Reject)
        assertTrue(ModelDownloadPolicy.decideResume(4096L, 500, null) is ResumeDecision.Reject)
        assertTrue(ModelDownloadPolicy.decideResume(4096L, 416, null) is ResumeDecision.Reject)
        assertTrue(ModelDownloadPolicy.decideResume(-1L, 200, null) is ResumeDecision.Reject)
    }

    @Test
    fun checksRemainingStorageNotWholeModelSize() {
        assertTrue(ModelDownloadPolicy.hasEnoughStorage(4096L, 8192L, 4096L))
        assertFalse(ModelDownloadPolicy.hasEnoughStorage(4095L, 8192L, 4096L))
        assertFalse(ModelDownloadPolicy.hasEnoughStorage(8192L, 4096L, 4097L))
    }

    @Test
    fun requiresReliableCompletionBoundaryBeforeInstallingUnknownSizeModels() {
        assertTrue(ModelDownloadPolicy.hasReliableCompletionBoundary(1024L, false, false, null, -1L))
        assertTrue(ModelDownloadPolicy.hasReliableCompletionBoundary(-1L, true, false, null, -1L))
        assertTrue(ModelDownloadPolicy.hasReliableCompletionBoundary(-1L, false, false, null, 1024L))
        assertTrue(ModelDownloadPolicy.hasReliableCompletionBoundary(-1L, false, true, 2048L, 1024L))
        assertFalse(ModelDownloadPolicy.hasReliableCompletionBoundary(-1L, false, false, null, -1L))
        assertFalse(ModelDownloadPolicy.hasReliableCompletionBoundary(-1L, false, false, null, 0L))
        assertFalse(ModelDownloadPolicy.hasReliableCompletionBoundary(-1L, false, true, null, 1024L))
        assertFalse(ModelDownloadPolicy.hasReliableCompletionBoundary(-1L, false, true, 0L, 1024L))
    }

    @Test
    fun validatesEachChunkAgainstAvailableStorageAndKnownTotal() {
        assertTrue(ModelDownloadPolicy.canWriteChunk(1024L, 512L, 2048L, 512L))
        assertFalse(ModelDownloadPolicy.canWriteChunk(1792L, 512L, 2048L, 4096L))
        assertFalse(ModelDownloadPolicy.canWriteChunk(1024L, 512L, 2048L, 511L))
        assertTrue(ModelDownloadPolicy.canWriteChunk(1024L, 512L, null, 512L))
        assertFalse(ModelDownloadPolicy.canWriteChunk(Long.MAX_VALUE, 1L, null, Long.MAX_VALUE))
        assertFalse(ModelDownloadPolicy.canWriteChunk(-1L, 1L, null, 10L))
        assertFalse(ModelDownloadPolicy.canWriteChunk(1L, 0L, null, 10L))
        assertFalse(ModelDownloadPolicy.canWriteChunk(1L, 1L, 0L, 10L))
    }

    @Test
    fun verifiesExpectedSizeWhenHubProvidesIt() {
        assertTrue(ModelDownloadPolicy.isExpectedSize(0L, 1024L))
        assertTrue(ModelDownloadPolicy.isExpectedSize(1024L, 1024L))
        assertFalse(ModelDownloadPolicy.isExpectedSize(1024L, 1023L))
    }

    @Test
    fun reusesInstalledModelOnlyWhenHubHashProvesContentIdentity() {
        val hash = "a".repeat(64)
        assertTrue(ModelDownloadPolicy.canReuseInstalledModel(true, 1024L, 1024L, hash, hash))
        assertTrue(ModelDownloadPolicy.canReuseInstalledModel(true, -1L, 1024L, hash, hash))
        assertFalse(ModelDownloadPolicy.canReuseInstalledModel(true, 1024L, 1024L, null, null))
        assertFalse(ModelDownloadPolicy.canReuseInstalledModel(true, 1024L, 1024L, hash, "b".repeat(64)))
        assertFalse(ModelDownloadPolicy.canReuseInstalledModel(true, 2048L, 1024L, hash, hash))
        assertFalse(ModelDownloadPolicy.canReuseInstalledModel(true, -1L, 0L, hash, hash))
        assertFalse(ModelDownloadPolicy.canReuseInstalledModel(false, 1024L, 1024L, hash, hash))
    }
}

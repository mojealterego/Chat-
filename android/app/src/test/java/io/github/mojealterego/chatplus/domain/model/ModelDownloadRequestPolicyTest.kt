package io.github.mojealterego.chatplus.domain.model

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class ModelDownloadRequestPolicyTest {
    private val repository = "owner/model"
    private val revision = "a".repeat(40)
    private val digest = "b".repeat(64)

    @Test
    fun acceptsPinnedValidGgufRequest() {
        assertNull(
            ModelDownloadRequestPolicy.validationError(
                repository, revision, "nested/Model-Q4_K_M.gguf", 1024L, digest
            )
        )
    }

    @Test
    fun rejectsBranchNameInsteadOfPinnedCommit() {
        assertEquals(
            "Model revision must be a pinned full commit SHA.",
            ModelDownloadRequestPolicy.validationError(
                repository, "main", "model.gguf", 1024L, digest
            )
        )
    }

    @Test
    fun rejectsTraversalAndEncodedPathSeparators() {
        val invalidPaths = listOf(
            "../model.gguf",
            "models/../model.gguf",
            "models/%2e%2e/model.gguf",
            "models%2fmodel.gguf",
            "models\\model.gguf",
            "/model.gguf",
            "models//model.gguf"
        )
        invalidPaths.forEach { path ->
            org.junit.Assert.assertNotNull(
                path,
                ModelDownloadRequestPolicy.validationError(
                    repository, revision, path, 1024L, digest
                )
            )
        }
    }

    @Test
    fun rejectsControlCharactersAndNonGgufFiles() {
        assertEquals(
            "Unsafe or unsupported GGUF model path.",
            ModelDownloadRequestPolicy.validationError(
                repository, revision, "models/bad" + 0.toChar() + ".gguf", 1024L, digest
            )
        )
        assertEquals(
            "Unsafe or unsupported GGUF model path.",
            ModelDownloadRequestPolicy.validationError(
                repository, revision, "models/readme.txt", 1024L, digest
            )
        )
    }

    @Test
    fun rejectsInvalidSizeAndDigestMetadata() {
        assertEquals(
            "GGUF model size must be positive when provided.",
            ModelDownloadRequestPolicy.validationError(
                repository, revision, "model.gguf", 0L, digest
            )
        )
        assertEquals(
            "GGUF model size must be positive when provided.",
            ModelDownloadRequestPolicy.validationError(
                repository, revision, "model.gguf", -2L, digest
            )
        )
        assertEquals(
            "Hub SHA-256 metadata must contain exactly 64 hexadecimal characters.",
            ModelDownloadRequestPolicy.validationError(
                repository, revision, "model.gguf", 1024L, "xyz"
            )
        )
    }

    @Test
    fun rejectsInvalidRepositoryAndOversizedPathSegment() {
        assertNotNull(
            ModelDownloadRequestPolicy.validationError(
                "../owner/model", revision, "model.gguf", 1024L, digest
            )
        )
        assertNotNull(
            ModelDownloadRequestPolicy.validationError(
                repository, revision, "${"x".repeat(256)}.gguf", 1024L, digest
            )
        )
    }

    @Test
    fun createsStableCaseInsensitiveRevisionTagsOnlyForPinnedShas() {
        val expected = "chatplus-revision:${revision}"
        assertEquals(expected, ModelDownloadRequestPolicy.revisionTag(revision))
        assertEquals(expected, ModelDownloadRequestPolicy.revisionTag(revision.uppercase()))

        var rejected = false
        try {
            ModelDownloadRequestPolicy.revisionTag("main")
        } catch (_: IllegalArgumentException) {
            rejected = true
        }
        org.junit.Assert.assertTrue(rejected)
    }

    private fun assertNotNull(value: Any?) {
        org.junit.Assert.assertNotNull(value)
    }
}

package io.github.mojealterego.chatplus.domain.model

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class GgufModelTest {
    @Test
    fun acceptsValidHubRepositoryIds() {
        assertTrue(HfRepoId.isValid("bartowski/Qwen2.5-3B-Instruct-GGUF"))
        assertTrue(HfRepoId.isValid("owner/model"))
    }

    @Test
    fun rejectsUrlsAndPathTraversalAsRepositoryIds() {
        assertFalse(HfRepoId.isValid("https://huggingface.co/owner/model"))
        assertFalse(HfRepoId.isValid("owner/../secret"))
        assertFalse(HfRepoId.isValid("owner//model"))
        assertFalse(HfRepoId.isValid("owner/model?download=true"))
    }

    @Test
    fun extractsQuantizationFromNestedGgufPath() {
        val file = GgufFile.fromHub(
            "Q4_K_M/model-Q4_K_M.gguf",
            1_000_000L,
            "a".repeat(64)
        )
        assertEquals("model-Q4_K_M.gguf", file.fileName)
        assertEquals("Q4_K_M", file.quantization)
        assertEquals("a".repeat(64), file.sha256)
    }

    @Test(expected = IllegalArgumentException::class)
    fun rejectsTraversalInGgufPath() {
        GgufFile.fromHub("../escape.gguf", 100L, null)
    }

    @Test(expected = IllegalArgumentException::class)
    fun rejectsNonGgufFile() {
        GgufFile.fromHub("model.safetensors", 100L, null)
    }

    @Test
    fun preservesUnknownHubFileSize() {
        val file = GgufFile.fromHub("model.gguf", -1L, null)
        assertEquals(-1L, file.sizeBytes)
        assertEquals("Unknown size", ModelSizeFormatter.format(file.sizeBytes))
    }

    @Test
    fun formatsModelSizes() {
        assertEquals("0 B", ModelSizeFormatter.format(0L))
        assertEquals("1.00 KB", ModelSizeFormatter.format(1024L))
        assertEquals("1.00 MB", ModelSizeFormatter.format(1024L * 1024L))
    }
}

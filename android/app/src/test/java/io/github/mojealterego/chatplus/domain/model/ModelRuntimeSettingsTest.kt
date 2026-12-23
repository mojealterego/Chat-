package io.github.mojealterego.chatplus.domain.model

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class ModelRuntimeSettingsTest {
    @Test
    fun defaultsAreValidAndSafeForCpuOnlyRuntime() {
        val settings = ModelRuntimeSettings()
        assertTrue(settings.validate().isEmpty())
        assertEquals(0, settings.gpuLayers)
        assertTrue(settings.useMmap)
        assertEquals(false, settings.useMlock)
    }

    @Test
    fun rejectsOutOfRangeRuntimeValues() {
        val settings = ModelRuntimeSettings(
            contextSize = 128,
            threads = 0,
            gpuLayers = 300,
            batchSize = 1,
            temperature = Float.NaN,
            topP = 1.5f,
            repeatPenalty = 3f
        )
        assertEquals(7, settings.validate().size)
    }

    @Test
    fun memoryLockRequiresMemoryMapping() {
        val settings = ModelRuntimeSettings(useMmap = false, useMlock = true)
        assertTrue(settings.validate().any { it.contains("Memory locking") })
        assertEquals(false, settings.normalized().useMlock)
    }

    @Test
    fun allBuiltInPresetsPassValidation() {
        ModelRuntimePreset.values().forEach { preset ->
            assertTrue("$preset must produce valid settings", preset.createSettings().validate().isEmpty())
        }
    }

    @Test
    fun normalizedSettingsStayInsideSupportedRanges() {
        val normalized = ModelRuntimeSettings(
            contextSize = 999_999,
            threads = 0,
            gpuLayers = -1,
            batchSize = 0,
            temperature = 4f,
            topP = -1f,
            repeatPenalty = 9f
        ).normalized()
        assertEquals(131072, normalized.contextSize)
        assertEquals(1, normalized.threads)
        assertEquals(0, normalized.gpuLayers)
        assertEquals(16, normalized.batchSize)
        assertEquals(2f, normalized.temperature)
        assertEquals(0f, normalized.topP)
        assertEquals(2f, normalized.repeatPenalty)
        assertTrue(normalized.validate().isEmpty())
    }
}

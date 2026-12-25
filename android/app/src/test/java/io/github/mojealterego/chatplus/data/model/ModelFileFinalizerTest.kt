package io.github.mojealterego.chatplus.data.model

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.IOException
import java.nio.file.Files

class ModelFileFinalizerTest {
    @Test
    fun replacesDestinationOnlyAfterVerifiedPartialExists() {
        val directory = Files.createTempDirectory("chatplus-finalizer").toFile()
        try {
            val partial = directory.resolve("model.gguf.part")
            val destination = directory.resolve("model.gguf")
            partial.writeBytes("new-verified-model".toByteArray())
            destination.writeBytes("old-model".toByteArray())

            ModelFileFinalizer.replaceVerifiedPartial(partial, destination)

            assertEquals("new-verified-model", destination.readText())
            assertFalse(partial.exists())
        } finally {
            directory.deleteRecursively()
        }
    }

    @Test
    fun keepsExistingDestinationWhenPartialIsMissing() {
        val directory = Files.createTempDirectory("chatplus-finalizer").toFile()
        try {
            val partial = directory.resolve("missing.gguf.part")
            val destination = directory.resolve("model.gguf")
            destination.writeText("old-model")

            try {
                ModelFileFinalizer.replaceVerifiedPartial(partial, destination)
                throw AssertionError("Expected IOException for missing partial file")
            } catch (_: IOException) {
                assertTrue(destination.exists())
                assertEquals("old-model", destination.readText())
            }
        } finally {
            directory.deleteRecursively()
        }
    }

    @Test
    fun rejectsCrossDirectoryReplacementWithoutTouchingDestination() {
        val root = Files.createTempDirectory("chatplus-finalizer").toFile()
        val sourceDirectory = root.resolve("source").apply { mkdirs() }
        val destinationDirectory = root.resolve("destination").apply { mkdirs() }
        try {
            val partial = sourceDirectory.resolve("model.gguf.part").apply {
                writeText("new-model")
            }
            val destination = destinationDirectory.resolve("model.gguf").apply {
                writeText("old-model")
            }

            try {
                ModelFileFinalizer.replaceVerifiedPartial(partial, destination)
                throw AssertionError("Expected IOException for cross-directory replacement")
            } catch (_: IOException) {
                assertEquals("old-model", destination.readText())
                assertTrue(partial.exists())
            }
        } finally {
            root.deleteRecursively()
        }
    }

    @Test
    fun rejectsSymlinkPartial() {
        val directory = Files.createTempDirectory("chatplus-finalizer").toFile()
        try {
            val target = directory.resolve("target").apply { writeText("not-a-partial") }
            val partial = directory.resolve("model.gguf.part")
            val destination = directory.resolve("model.gguf").apply { writeText("old-model") }
            try {
                Files.createSymbolicLink(partial.toPath(), target.toPath())
            } catch (_: UnsupportedOperationException) {
                return
            }

            try {
                ModelFileFinalizer.replaceVerifiedPartial(partial, destination)
                throw AssertionError("Expected IOException for symlink partial")
            } catch (_: IOException) {
                assertEquals("old-model", destination.readText())
                assertTrue(target.exists())
            }
        } finally {
            directory.deleteRecursively()
        }
    }
}

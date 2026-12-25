package io.github.mojealterego.chatplus.data.model

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.IOException
import java.nio.file.Files

class ModelFileIntegrityTest {
    @Test
    fun computesKnownSha256ForRegularFile() {
        val directory = Files.createTempDirectory("chatplus-file-integrity").toFile()
        try {
            val file = directory.resolve("model.gguf").apply { writeText("abc") }
            assertEquals(
                "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
                ModelFileIntegrity.sha256(file)
            )
        } finally {
            directory.deleteRecursively()
        }
    }

    @Test
    fun rejectsSymbolicLinksWithoutReadingTheirTargets() {
        val directory = Files.createTempDirectory("chatplus-file-integrity").toFile()
        try {
            val target = directory.resolve("target").apply { writeText("preserve") }
            val link = directory.resolve("model.gguf")
            Files.createSymbolicLink(link.toPath(), target.toPath())
            try {
                ModelFileIntegrity.sha256(link)
                throw AssertionError("Expected symlink hash input to be rejected")
            } catch (_: IOException) {
                assertEquals("preserve", target.readText())
            }
        } finally {
            directory.deleteRecursively()
        }
    }

    @Test
    fun rejectsDirectoriesAndMissingFiles() {
        val directory = Files.createTempDirectory("chatplus-file-integrity").toFile()
        try {
            listOf(directory, directory.resolve("missing.gguf")).forEach { path ->
                try {
                    ModelFileIntegrity.sha256(path)
                    throw AssertionError("Expected non-regular hash input to be rejected")
                } catch (_: IOException) {
                    assertTrue(true)
                }
            }
        } finally {
            directory.deleteRecursively()
        }
    }
}

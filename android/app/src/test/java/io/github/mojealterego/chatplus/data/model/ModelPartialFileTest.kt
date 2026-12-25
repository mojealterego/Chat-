package io.github.mojealterego.chatplus.data.model

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.IOException
import java.nio.file.Files

class ModelPartialFileTest {
    @Test
    fun readsOnlyRegularPartialFiles() {
        val directory = Files.createTempDirectory("chatplus-partial").toFile()
        try {
            val partial = directory.resolve("model.gguf.part")
            assertEquals(0L, ModelPartialFile.sizeOrZero(partial))
            partial.writeBytes(byteArrayOf(1, 2, 3))
            assertEquals(3L, ModelPartialFile.sizeOrZero(partial))
        } finally {
            directory.deleteRecursively()
        }
    }

    @Test
    fun rejectsSymlinkPartialBeforeReadingOrWriting() {
        val directory = Files.createTempDirectory("chatplus-partial").toFile()
        try {
            val target = directory.resolve("target").apply { writeText("do-not-touch") }
            val partial = directory.resolve("model.gguf.part")
            try {
                Files.createSymbolicLink(partial.toPath(), target.toPath())
            } catch (_: UnsupportedOperationException) {
                return
            }
            try {
                ModelPartialFile.sizeOrZero(partial)
                throw AssertionError("Expected symlink to be rejected")
            } catch (_: IOException) {
                assertEquals("do-not-touch", target.readText())
            }
            try {
                ModelPartialFile.openForWrite(partial, append = true, expectedExistingBytes = 11L)
                throw AssertionError("Expected symlink write to be rejected")
            } catch (_: IOException) {
                assertEquals("do-not-touch", target.readText())
            }
        } finally {
            directory.deleteRecursively()
        }
    }

    @Test
    fun appendsOnlyWhenExistingSizeMatchesExpectedOffset() {
        val directory = Files.createTempDirectory("chatplus-partial").toFile()
        try {
            val partial = directory.resolve("model.gguf.part").apply { writeText("abc") }
            ModelPartialFile.openForWrite(partial, append = true, expectedExistingBytes = 3L).use {
                it.write("def".toByteArray())
            }
            assertEquals("abcdef", partial.readText())

            try {
                ModelPartialFile.openForWrite(partial, append = true, expectedExistingBytes = 3L)
                throw AssertionError("Expected size mismatch to be rejected")
            } catch (_: IOException) {
                assertEquals("abcdef", partial.readText())
            }
        } finally {
            directory.deleteRecursively()
        }
    }

    @Test
    fun revisionScopedPartialsAreStableDistinctAndFilenameBounded() {
        val directory = Files.createTempDirectory("chatplus-partial-revisions").toFile()
        try {
            val destination = directory.resolve("x".repeat(245) + ".gguf")
            val revisionA = "a".repeat(40)
            val revisionB = "b".repeat(40)
            val first = ModelPartialFile.forRevision(destination, revisionA)
            val same = ModelPartialFile.forRevision(destination, revisionA.uppercase())
            val second = ModelPartialFile.forRevision(destination, revisionB)

            assertEquals(first, same)
            assertFalse(first == second)
            assertEquals(destination.parentFile, first.parentFile)
            assertTrue(first.name.length < 64)
            assertTrue(first.name.endsWith(".part"))
            try {
                ModelPartialFile.forRevision(destination, "main")
                throw AssertionError("Expected mutable revision to be rejected")
            } catch (_: IOException) {
                assertTrue(true)
            }
        } finally {
            directory.deleteRecursively()
        }
    }

    @Test
    fun stalePartialCleanupDoesNotTouchOtherModelFiles() {
        val directory = Files.createTempDirectory("chatplus-partial-cleanup").toFile()
        try {
            val firstDestination = directory.resolve("first.gguf")
            val secondDestination = directory.resolve("second.gguf")
            val revisionA = "a".repeat(40)
            val revisionB = "b".repeat(40)
            val firstPartial = ModelPartialFile.forRevision(firstDestination, revisionA).apply {
                writeText("first")
            }
            val staleFirstPartial = ModelPartialFile.forRevision(firstDestination, revisionB).apply {
                writeText("stale-first")
            }
            val secondPartial = ModelPartialFile.forRevision(secondDestination, revisionA).apply {
                writeText("second")
            }

            ModelPartialFile.deleteStalePartials(firstDestination)

            assertFalse(firstPartial.exists())
            assertFalse(staleFirstPartial.exists())
            assertTrue(secondPartial.exists())
            assertEquals("second", secondPartial.readText())
        } finally {
            directory.deleteRecursively()
        }
    }

    @Test
    fun revisionScopedPartialsAreStableDistinctAndFilenameBounded() {
        val directory = Files.createTempDirectory("chatplus-partial-revisions").toFile()
        try {
            val destination = directory.resolve("x".repeat(245) + ".gguf")
            val revisionA = "a".repeat(40)
            val revisionB = "b".repeat(40)
            val first = ModelPartialFile.forRevision(destination, revisionA)
            val same = ModelPartialFile.forRevision(destination, revisionA.uppercase())
            val second = ModelPartialFile.forRevision(destination, revisionB)

            assertEquals(first, same)
            assertFalse(first == second)
            assertEquals(destination.parentFile, first.parentFile)
            assertTrue(first.name.length < 64)
            assertTrue(first.name.endsWith(".part"))

            var mutableRevisionRejected = false
            try {
                ModelPartialFile.forRevision(destination, "main")
            } catch (_: IOException) {
                mutableRevisionRejected = true
            }
            assertTrue(mutableRevisionRejected)
        } finally {
            directory.deleteRecursively()
        }
    }

    @Test
    fun freshWriteTruncatesOnlyTheRegularPartial() {
        val directory = Files.createTempDirectory("chatplus-partial").toFile()
        try {
            val partial = directory.resolve("model.gguf.part").apply { writeText("old-data") }
            ModelPartialFile.openForWrite(partial, append = false, expectedExistingBytes = 0L).use {
                it.write("fresh".toByteArray())
            }
            assertEquals("fresh", partial.readText())
            assertTrue(partial.isFile)
            assertFalse(Files.isSymbolicLink(partial.toPath()))
        } finally {
            directory.deleteRecursively()
        }
    }
}

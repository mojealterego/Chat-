package io.github.mojealterego.chatplus.data.model

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.IOException
import java.nio.file.Files

class ModelStorageSafetyTest {
    @Test
    fun createsOnlyDirectChildDirectories() {
        val root = Files.createTempDirectory("chatplus-storage-root").toFile()
        try {
            val child = ModelStorageSafety.ensureChildDirectory(root.resolve("models"), root)
            assertEquals(root.canonicalFile, child.parentFile)
            try {
                ModelStorageSafety.ensureChildDirectory(root.resolve("nested/models"), root)
                throw AssertionError("Expected nested path to be rejected")
            } catch (_: IOException) {
                assertTrue(true)
            }
        } finally {
            root.deleteRecursively()
        }
    }

    @Test
    fun rejectsSymlinkStorageDirectory() {
        val root = Files.createTempDirectory("chatplus-storage-root").toFile()
        val outside = Files.createTempDirectory("chatplus-storage-outside").toFile()
        try {
            val link = root.resolve("models")
            Files.createSymbolicLink(link.toPath(), outside.toPath())
            try {
                ModelStorageSafety.ensureChildDirectory(link, root)
                throw AssertionError("Expected storage symlink to be rejected")
            } catch (_: IOException) {
                assertTrue(outside.isDirectory)
            }
        } finally {
            root.deleteRecursively()
            outside.deleteRecursively()
        }
    }

    @Test
    fun resolvesNestedModelPathsInsideRepositoryOnly() {
        val root = Files.createTempDirectory("chatplus-repository").toFile()
        try {
            val nested = root.resolve("nested")
            Files.createDirectory(nested)
            val resolved = ModelStorageSafety.resolveDestination(root, "nested/model.gguf")
            assertEquals(nested.resolve("model.gguf").canonicalFile, resolved)
        } finally {
            root.deleteRecursively()
        }
    }

    @Test
    fun rejectsTraversalAndEncodedPaths() {
        val root = Files.createTempDirectory("chatplus-repository").toFile()
        try {
            listOf("../model.gguf", "nested/../model.gguf", "model%2fother.gguf", "folder\\model.gguf")
                .forEach { path ->
                    try {
                        ModelStorageSafety.resolveDestination(root, path)
                        throw AssertionError("Expected unsafe model path to be rejected: $path")
                    } catch (_: IOException) {
                        assertTrue(true)
                    }
                }
        } finally {
            root.deleteRecursively()
        }
    }

    @Test
    fun rejectsSymlinkInIntermediatePathAndFinalFile() {
        val root = Files.createTempDirectory("chatplus-repository").toFile()
        val outside = Files.createTempDirectory("chatplus-repository-outside").toFile()
        try {
            val linkDirectory = root.resolve("linked")
            Files.createSymbolicLink(linkDirectory.toPath(), outside.toPath())
            try {
                ModelStorageSafety.resolveDestination(root, "linked/model.gguf")
                throw AssertionError("Expected intermediate symlink to be rejected")
            } catch (_: IOException) {
                assertTrue(outside.isDirectory)
            }

            val externalModel = outside.resolve("target.gguf").apply { writeText("keep") }
            val finalLink = root.resolve("model.gguf")
            Files.createSymbolicLink(finalLink.toPath(), externalModel.toPath())
            try {
                ModelStorageSafety.resolveDestination(root, "model.gguf")
                throw AssertionError("Expected final symlink to be rejected")
            } catch (_: IOException) {
                assertEquals("keep", externalModel.readText())
            }
        } finally {
            root.deleteRecursively()
            outside.deleteRecursively()
        }
    }

    @Test
    fun listsRegularModelsWithoutFollowingSymlinkDirectories() {
        val root = Files.createTempDirectory("chatplus-model-list").toFile()
        val outside = Files.createTempDirectory("chatplus-model-list-outside").toFile()
        try {
            val visible = root.resolve("visible/model.gguf")
            visible.parentFile.mkdirs()
            visible.writeText("inside")
            val external = outside.resolve("hidden.gguf").apply { writeText("outside") }
            Files.createSymbolicLink(root.resolve("linked").toPath(), outside.toPath())

            val listed = ModelStorageSafety.listRegularFiles(root, "gguf")
            assertEquals(listOf(visible.canonicalFile), listed)
            assertTrue(external.exists())
        } finally {
            root.deleteRecursively()
            outside.deleteRecursively()
        }
    }

    @Test
    fun rejectsSymlinkModelListingRoot() {
        val root = Files.createTempDirectory("chatplus-model-list-root").toFile()
        val outside = Files.createTempDirectory("chatplus-model-list-outside").toFile()
        try {
            val link = root.resolve("models")
            Files.createSymbolicLink(link.toPath(), outside.toPath())
            try {
                ModelStorageSafety.listRegularFiles(link, "gguf")
                throw AssertionError("Expected symlink listing root to be rejected")
            } catch (_: IOException) {
                assertTrue(outside.isDirectory)
            }
        } finally {
            root.deleteRecursively()
            outside.deleteRecursively()
        }
    }

    @Test
    fun rejectsExistingNonDirectoryParentAndDirectoryAsModelFile() {
        val root = Files.createTempDirectory("chatplus-repository").toFile()
        try {
            root.resolve("not-a-directory").writeText("data")
            root.resolve("directory.gguf").mkdirs()
            listOf("not-a-directory/model.gguf", "directory.gguf").forEach { path ->
                try {
                    ModelStorageSafety.resolveDestination(root, path)
                    throw AssertionError("Expected invalid path type to be rejected: $path")
                } catch (_: IOException) {
                    assertTrue(true)
                }
            }
        } finally {
            root.deleteRecursively()
        }
    }
}

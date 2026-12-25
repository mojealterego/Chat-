package io.github.mojealterego.chatplus.data.model

import java.nio.file.Files

fun main() {
    var checks = 0
    fun expect(condition: Boolean, label: String) {
        check(condition) { label }
        checks += 1
    }

    val root = Files.createTempDirectory("chatplus-storage-smoke").toFile()
    val outside = Files.createTempDirectory("chatplus-storage-outside-smoke").toFile()
    try {
        val repository = ModelStorageSafety.ensureChildDirectory(root.resolve("repository"), root)
        expect(repository.isDirectory, "safe repository directory is created")
        expect(repository.parentFile == root.canonicalFile, "repository directory remains a direct child")
        expect(
            ModelStorageSafety.resolveDestination(repository, "nested/model.gguf") ==
                repository.resolve("nested/model.gguf").canonicalFile,
            "nested GGUF path resolves inside repository"
        )

        var traversalRejected = false
        try {
            ModelStorageSafety.resolveDestination(repository, "../escape.gguf")
        } catch (_: java.io.IOException) {
            traversalRejected = true
        }
        expect(traversalRejected, "path traversal is rejected")

        val intermediateLink = repository.resolve("linked")
        Files.createSymbolicLink(intermediateLink.toPath(), outside.toPath())
        var intermediateLinkRejected = false
        try {
            ModelStorageSafety.resolveDestination(repository, "linked/escape.gguf")
        } catch (_: java.io.IOException) {
            intermediateLinkRejected = true
        }
        expect(intermediateLinkRejected, "intermediate symlink is rejected")

        val externalModel = outside.resolve("target.gguf").apply { writeText("preserve") }
        val finalLink = repository.resolve("target.gguf")
        Files.createSymbolicLink(finalLink.toPath(), externalModel.toPath())
        var finalLinkRejected = false
        try {
            ModelStorageSafety.resolveDestination(repository, "target.gguf")
        } catch (_: java.io.IOException) {
            finalLinkRejected = true
        }
        expect(finalLinkRejected, "final model symlink is rejected")
        expect(externalModel.readText() == "preserve", "symlink target remains unchanged")

        var repositoryLinkRejected = false
        try {
            ModelStorageSafety.ensureChildDirectory(root.resolve("repository-link"), root).also {
                root.resolve("repository-link").deleteRecursively()
                Files.createSymbolicLink(root.resolve("repository-link").toPath(), outside.toPath())
                ModelStorageSafety.ensureChildDirectory(root.resolve("repository-link"), root)
            }
        } catch (_: java.io.IOException) {
            repositoryLinkRejected = true
        }
        expect(repositoryLinkRejected, "symlink repository directory is rejected")

        val visibleModel = repository.resolve("visible/model.gguf")
        visibleModel.parentFile.mkdirs()
        visibleModel.writeText("inside")
        val externalModelForListing = outside.resolve("hidden.gguf").apply { writeText("outside") }
        val listingLink = repository.resolve("listing-link")
        Files.createSymbolicLink(listingLink.toPath(), outside.toPath())
        val listed = ModelStorageSafety.listRegularFiles(repository, "gguf")
        expect(listed == listOf(visibleModel.canonicalFile), "model listing does not follow symlink directories")
        expect(externalModelForListing.exists(), "external model remains present but is not enumerated")

        var symlinkRootListingRejected = false
        try {
            ModelStorageSafety.listRegularFiles(root.resolve("repository-link"), "gguf")
        } catch (_: java.io.IOException) {
            symlinkRootListingRejected = true
        }
        expect(symlinkRootListingRejected, "symlink listing root is rejected")

        println("Chat+ model storage safety smoke checks: PASS ($checks assertions)")
    } finally {
        root.deleteRecursively()
        outside.deleteRecursively()
    }
}

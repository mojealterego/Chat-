package io.github.mojealterego.chatplus.data.model

import java.nio.file.Files

fun main() {
    var checks = 0
    fun expect(condition: Boolean, label: String) {
        check(condition) { label }
        checks += 1
    }

    val directory = Files.createTempDirectory("chatplus-partial-smoke").toFile()
    try {
        val partial = directory.resolve("model.gguf.part")
        expect(ModelPartialFile.sizeOrZero(partial) == 0L, "missing partial has zero size")
        ModelPartialFile.openForWrite(partial, append = false, expectedExistingBytes = 0L).use {
            it.write("abc".toByteArray())
        }
        expect(ModelPartialFile.sizeOrZero(partial) == 3L, "new partial size is inspected")
        ModelPartialFile.openForWrite(partial, append = true, expectedExistingBytes = 3L).use {
            it.write("def".toByteArray())
        }
        expect(partial.readText() == "abcdef", "valid resume appends bytes")

        var changedOffsetRejected = false
        try {
            ModelPartialFile.openForWrite(partial, append = true, expectedExistingBytes = 3L)
        } catch (_: java.io.IOException) {
            changedOffsetRejected = true
        }
        expect(changedOffsetRejected, "changed partial size is rejected")

        val target = directory.resolve("symlink-target").apply { writeText("preserve-this") }
        val link = directory.resolve("symlink-partial")
        Files.createSymbolicLink(link.toPath(), target.toPath())

        var symlinkReadRejected = false
        try {
            ModelPartialFile.sizeOrZero(link)
        } catch (_: java.io.IOException) {
            symlinkReadRejected = true
        }
        expect(symlinkReadRejected, "symlink is rejected during size inspection")

        var symlinkAppendRejected = false
        try {
            ModelPartialFile.openForWrite(link, append = true, expectedExistingBytes = 13L).use {
                it.write("overwrite".toByteArray())
            }
        } catch (_: java.io.IOException) {
            symlinkAppendRejected = true
        }
        expect(symlinkAppendRejected, "symlink is rejected during append open")

        var symlinkTruncateRejected = false
        try {
            ModelPartialFile.openForWrite(link, append = false, expectedExistingBytes = 0L).use {
                it.write("overwrite".toByteArray())
            }
        } catch (_: java.io.IOException) {
            symlinkTruncateRejected = true
        }
        expect(symlinkTruncateRejected, "symlink is rejected during fresh write open")
        expect(target.readText() == "preserve-this", "symlink target remains unchanged")

        val directoryPartial = directory.resolve("directory.gguf.part").apply { mkdirs() }
        var freshDirectoryRejected = false
        try {
            ModelPartialFile.openForWrite(directoryPartial, append = false, expectedExistingBytes = 0L)
        } catch (_: java.io.IOException) {
            freshDirectoryRejected = true
        }
        expect(freshDirectoryRejected, "fresh write rejects a directory partial")
        var appendDirectoryRejected = false
        try {
            ModelPartialFile.openForWrite(directoryPartial, append = true, expectedExistingBytes = 0L)
        } catch (_: java.io.IOException) {
            appendDirectoryRejected = true
        }
        expect(appendDirectoryRejected, "resume rejects a directory partial")

        val longDestination = directory.resolve("x".repeat(245) + ".gguf")
        val revisionA = "a".repeat(40)
        val revisionB = "b".repeat(40)
        val revisionPartialA = ModelPartialFile.forRevision(longDestination, revisionA)
        val revisionPartialSame = ModelPartialFile.forRevision(longDestination, revisionA.uppercase())
        val revisionPartialB = ModelPartialFile.forRevision(longDestination, revisionB)
        expect(revisionPartialA == revisionPartialSame, "same immutable revision maps to same partial")
        expect(revisionPartialA != revisionPartialB, "different revisions use isolated partials")
        expect(revisionPartialA.parentFile == longDestination.parentFile, "partial remains on destination filesystem")
        expect(revisionPartialA.name.length < 64, "partial basename remains bounded")
        var mutableRevisionRejected = false
        try {
            ModelPartialFile.forRevision(longDestination, "main")
        } catch (_: java.io.IOException) {
            mutableRevisionRejected = true
        }
        expect(mutableRevisionRejected, "mutable revision cannot name a partial file")

        val firstDestination = directory.resolve("first.gguf")
        val secondDestination = directory.resolve("second.gguf")
        val firstPartial = ModelPartialFile.forRevision(firstDestination, revisionA).apply {
            writeText("first")
        }
        val staleFirstPartial = ModelPartialFile.forRevision(firstDestination, revisionB).apply {
            writeText("stale-first")
        }
        val secondPartial = ModelPartialFile.forRevision(secondDestination, revisionA).apply {
            writeText("second")
        }
        val legacyPartial = directory.resolve("first.gguf.part").apply { writeText("legacy") }
        ModelPartialFile.deleteStalePartials(firstDestination)
        expect(
            !firstPartial.exists() && !staleFirstPartial.exists() &&
                secondPartial.exists() && secondPartial.readText() == "second",
            "cleanup removes only stale partials for the completed destination"
        )
        expect(!legacyPartial.exists(), "cleanup removes the legacy unscoped partial path")

        println("Chat+ model partial-file smoke checks: PASS ($checks assertions)")
    } finally {
        directory.deleteRecursively()
    }
}

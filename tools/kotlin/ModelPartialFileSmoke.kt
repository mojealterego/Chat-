package io.github.mojealterego.chatplus.data.model

import java.nio.file.Files

fun main() {
    val directory = Files.createTempDirectory("chatplus-partial-smoke").toFile()
    try {
        val partial = directory.resolve("model.gguf.part")
        check(ModelPartialFile.sizeOrZero(partial) == 0L) { "missing partial has zero size" }
        ModelPartialFile.openForWrite(partial, append = false, expectedExistingBytes = 0L).use {
            it.write("abc".toByteArray())
        }
        check(ModelPartialFile.sizeOrZero(partial) == 3L) { "new partial size is inspected" }
        ModelPartialFile.openForWrite(partial, append = true, expectedExistingBytes = 3L).use {
            it.write("def".toByteArray())
        }
        check(partial.readText() == "abcdef") { "valid resume appends bytes" }

        var rejected = false
        try {
            ModelPartialFile.openForWrite(partial, append = true, expectedExistingBytes = 3L)
        } catch (_: java.io.IOException) {
            rejected = true
        }
        check(rejected) { "changed partial size is rejected" }

        val target = directory.resolve("symlink-target").apply { writeText("preserve-this") }
        val link = directory.resolve("symlink-partial")
        Files.createSymbolicLink(link.toPath(), target.toPath())

        var symlinkReadRejected = false
        try {
            ModelPartialFile.sizeOrZero(link)
        } catch (_: java.io.IOException) {
            symlinkReadRejected = true
        }
        check(symlinkReadRejected) { "symlink is rejected during size inspection" }

        var symlinkAppendRejected = false
        try {
            ModelPartialFile.openForWrite(link, append = true, expectedExistingBytes = 13L).use {
                it.write("overwrite".toByteArray())
            }
        } catch (_: java.io.IOException) {
            symlinkAppendRejected = true
        }
        check(symlinkAppendRejected) { "symlink is rejected during append open" }

        var symlinkTruncateRejected = false
        try {
            ModelPartialFile.openForWrite(link, append = false, expectedExistingBytes = 0L).use {
                it.write("overwrite".toByteArray())
            }
        } catch (_: java.io.IOException) {
            symlinkTruncateRejected = true
        }
        check(symlinkTruncateRejected) { "symlink is rejected during fresh write open" }
        check(target.readText() == "preserve-this") { "symlink target remains unchanged" }

        val longDestination = directory.resolve("x".repeat(245) + ".gguf")
        val revisionA = "a".repeat(40)
        val revisionB = "b".repeat(40)
        val revisionPartialA = ModelPartialFile.forRevision(longDestination, revisionA)
        val revisionPartialSame = ModelPartialFile.forRevision(longDestination, revisionA.uppercase())
        val revisionPartialB = ModelPartialFile.forRevision(longDestination, revisionB)
        check(revisionPartialA == revisionPartialSame) { "same immutable revision maps to same partial" }
        check(revisionPartialA != revisionPartialB) { "different revisions use isolated partials" }
        check(revisionPartialA.parentFile == longDestination.parentFile) { "partial remains on destination filesystem" }
        check(revisionPartialA.name.length < 64) { "partial basename remains below filesystem component limit" }
        var mutableRevisionRejected = false
        try {
            ModelPartialFile.forRevision(longDestination, "main")
        } catch (_: java.io.IOException) {
            mutableRevisionRejected = true
        }
        check(mutableRevisionRejected) { "mutable revision cannot name a partial file" }

        println("Chat+ model partial-file smoke checks: PASS (13 assertions)")
    } finally {
        directory.deleteRecursively()
    }
}

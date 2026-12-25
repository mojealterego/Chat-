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
        println("Chat+ model partial-file smoke checks: PASS (5 assertions)")
    } finally {
        directory.deleteRecursively()
    }
}

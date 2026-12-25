package io.github.mojealterego.chatplus.data.model

import java.nio.file.Files

fun main() {
    val directory = Files.createTempDirectory("chatplus-finalizer-smoke").toFile()
    try {
        val partial = directory.resolve("model.gguf.part").apply { writeText("new-verified-model") }
        val destination = directory.resolve("model.gguf").apply { writeText("old-model") }
        ModelFileFinalizer.replaceVerifiedPartial(partial, destination)
        check(destination.readText() == "new-verified-model") { "verified partial replaces old destination" }
        check(!partial.exists()) { "partial path is atomically consumed" }
        check(destination.isFile) { "installed model remains a regular file" }

        val missing = directory.resolve("missing.gguf.part")
        val secondDestination = directory.resolve("second.gguf").apply { writeText("preserve-me") }
        var rejected = false
        try {
            ModelFileFinalizer.replaceVerifiedPartial(missing, secondDestination)
        } catch (_: java.io.IOException) {
            rejected = true
        }
        check(rejected) { "missing partial is rejected" }
        check(secondDestination.readText() == "preserve-me") { "failed install preserves old destination" }

        println("Chat+ model file finalizer smoke checks: PASS (5 assertions)")
    } finally {
        directory.deleteRecursively()
    }
}

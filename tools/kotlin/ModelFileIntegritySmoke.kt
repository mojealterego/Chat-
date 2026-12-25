package io.github.mojealterego.chatplus.data.model

import java.nio.file.Files

fun main() {
    var checks = 0
    fun expect(condition: Boolean, label: String) {
        check(condition) { label }
        checks += 1
    }

    val directory = Files.createTempDirectory("chatplus-file-integrity-smoke").toFile()
    try {
        val file = directory.resolve("model.gguf").apply { writeText("abc") }
        expect(
            ModelFileIntegrity.sha256(file) ==
                "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
            "known regular-file SHA-256 matches"
        )
        expect(file.isFile, "regular model file remains present")

        val target = directory.resolve("target").apply { writeText("preserve") }
        val link = directory.resolve("linked.gguf")
        Files.createSymbolicLink(link.toPath(), target.toPath())
        var symlinkRejected = false
        try {
            ModelFileIntegrity.sha256(link)
        } catch (_: java.io.IOException) {
            symlinkRejected = true
        }
        expect(symlinkRejected, "symlink hash input is rejected")
        expect(target.readText() == "preserve", "symlink target remains unchanged")

        var directoryRejected = false
        try {
            ModelFileIntegrity.sha256(directory)
        } catch (_: java.io.IOException) {
            directoryRejected = true
        }
        expect(directoryRejected, "directory hash input is rejected")
        println("Chat+ model file integrity smoke checks: PASS ($checks assertions)")
    } finally {
        directory.deleteRecursively()
    }
}

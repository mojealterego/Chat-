package pl.mojealterego.chatplus.gamebuilder

import java.io.File
import java.security.MessageDigest

/**
 * Warstwa Kotlin rdzenia czatu — kontrakt zgodny z
 * chatcore/contracts.py (ModelEngine: generate + model_status)
 * i chatcore/chat.py (mock deterministyczny, adapter llama.cpp
 * fail-closed). Kod własny; llama.cpp (MIT, ggml authors) jest
 * zależnością natywną przypiętą commitem f7b4d5d, nie kopią w repo
 * (NOTICE w korzeniu, docs/PRZYPINANIE-WERSJI.md poz. 53).
 */
internal interface ModelEngine {
    val name: String
    fun generate(prompt: String, maxTokens: Int = 512): String
    fun modelStatus(): Map<String, String>
}

/**
 * Deterministyczny mock: ten sam tekst co chatcore/chat.py.
 * Numer tury liczony z historii w prompcie (jak MockChatEngine),
 * nie z licznika instancji - dzieki temu modul Czat i petla
 * glosowa modulu Glos, wspoldzielace historie, numeruja tury
 * spojnie niezaleznie od tego, ktory ekran wysyla wiadomosc.
 */
internal class MockModelEngine : ModelEngine {
    override val name = "mock"

    override fun generate(prompt: String, maxTokens: Int): String {
        val turns = prompt.lineSequence()
            .count { it.startsWith("Użytkownik:") }
            .coerceAtLeast(1)
        val user = prompt.substringAfterLast("Użytkownik:").substringBefore("\nAsystent:").trim()
        return "[mock, tura $turns] Rozumiem: „$user”. Prawdziwa odpowiedź " +
            "pojawi się po podłączeniu modelu GGUF z katalogu."
    }

    override fun modelStatus() = mapOf(
        "engine" to name,
        "state" to "mock (bez wag GGUF, 0 zł)",
        "llama_cpp_commit" to LLAMA_CPP_COMMIT
    )
}

/**
 * Prawdziwy silnik przez JNI (cpp/chatplus_llama_jni.cpp).
 * Fail-closed jak chatcore/manager.py: model GGUF ładuje się tylko
 * po weryfikacji SHA-256 względem katalogu; bez hasha, bez pliku
 * albo przy stubie JNI generate() rzuca wyjątek zamiast udawać
 * odpowiedź. Biblioteka natywna buduje się tylko z właściwością
 * Gradle chatplus.native=true (patrz NATIVE-LLAMA.md).
 */
internal class LlamaCppModelEngine(
    private val modelFile: File?,
    private val expectedSha256: String?
) : ModelEngine {
    override val name = "llama.cpp"
    private var loaded = false

    override fun generate(prompt: String, maxTokens: Int): String {
        ensureLoaded()
        return nativeGenerate(prompt, maxTokens)
            ?: throw IllegalStateException(
                "llama.cpp: generowanie nieudane (stub JNI albo brak modelu) " +
                    "— czat działa na mocku do czasu intake wag")
    }

    override fun modelStatus(): Map<String, String> = mapOf(
        "engine" to name,
        "state" to if (loaded) "model załadowany" else nativeStatusSafe(),
        "llama_cpp_commit" to LLAMA_CPP_COMMIT,
        "model" to (modelFile?.name ?: "brak"),
        "sha256" to (expectedSha256 ?: "do uzupełnienia przy intake wag")
    )

    fun cancel(): Result<Unit> = runCatching { nativeCancel() }

    fun release(): Result<Unit> = runCatching {
        nativeFree()
        loaded = false
    }

    private fun ensureLoaded() {
        if (loaded) return
        val file = modelFile ?: throw IllegalStateException(
            "llama.cpp: brak modelu GGUF (stan ready) — czat działa na mocku")
        val sha = expectedSha256 ?: throw IllegalStateException(
            "llama.cpp: brak SHA-256 w katalogu — model nie jest ready (fail-closed)")
        require(file.isFile) { "llama.cpp: plik modelu nie istnieje: ${file.name}" }
        require(sha256(file) == sha.lowercase()) {
            "llama.cpp: SHA-256 modelu niezgodny z katalogiem — odrzucam (fail-closed)"
        }
        val rc = nativeLoad(file.absolutePath)
        check(rc == 0) {
            "llama.cpp: nativeLoad rc=$rc (stub JNI = -100, brak LLAMA_CPP_DIR w buildzie)"
        }
        loaded = true
    }

    private fun nativeStatusSafe(): String = try {
        nativeStatus()
    } catch (e: UnsatisfiedLinkError) {
        "biblioteka natywna niezbudowana (chatplus.native=true + NDK) — mock"
    }

    private external fun nativeLoad(modelPath: String): Int
    private external fun nativeGenerate(prompt: String, maxTokens: Int): String?
    private external fun nativeCancel()
    private external fun nativeStatus(): String
    private external fun nativeFree()

    companion object {
        const val LLAMA_CPP_COMMIT = "f7b4d5d"

        init {
            try {
                System.loadLibrary("chatplus_llama")
            } catch (e: UnsatisfiedLinkError) {
                // Build bez warstwy natywnej: status raportuje brak,
                // generate() fail-closed, UI zostaje na mocku.
            }
        }

        fun sha256(file: File): String {
            val digest = MessageDigest.getInstance("SHA-256")
            file.inputStream().use { input ->
                val buffer = ByteArray(64 * 1024)
                while (true) {
                    val read = input.read(buffer)
                    if (read < 0) break
                    digest.update(buffer, 0, read)
                }
            }
            return digest.digest().joinToString("") { "%02x".format(it) }
        }
    }
}

/** Prompt jak chatcore/chat.py build_prompt. */
internal fun buildChatPrompt(history: List<Pair<String, String>>, userText: String): String {
    val lines = mutableListOf(
        "System: Jesteś Chat+, lokalnym asystentem. Odpowiadaj po polsku, konkretnie.")
    history.forEach { (role, text) ->
        lines += "${if (role == "user") "Użytkownik" else "Asystent"}: $text"
    }
    lines += "Użytkownik: $userText"
    lines += "Asystent:"
    return lines.joinToString("\n")
}

package pl.mojealterego.chatplus.gamebuilder

/**
 * Menedzer modeli GGUF w Androidzie (odpowiednik chatcore/catalog.py
 * i chatcore/manager.py). Katalog to kontrakt: licencja, status
 * intake i miejsce na SHA-256 konkretnego pliku. Wag NIE pobieramy,
 * dopoki intake nie wpisze source_repo/file_name/size_bytes/SHA-256
 * i statusu gotowy-do-pobrania — blokada fail-closed jak w Pythonie
 * (download_blocker). Token Hugging Face trzyma Android Keystore
 * (AES/GCM, alias chatplus_hf_token); szyfrogram w filesDir, token
 * nigdy w repo, logach ani w tekscie jawnym na dysku.
 */
import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import java.io.File
import java.io.FileOutputStream
import java.net.HttpURLConnection
import java.net.URL
import java.security.KeyStore
import java.security.MessageDigest
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

internal enum class IntakeStatus(val key: String) {
    PRZYGOTOWANY("przygotowany"),
    GOTOWY_DO_POBRANIA("gotowy-do-pobrania"),
    POBRANY("pobrany"),
    ZWERYFIKOWANY("zweryfikowany"),
    ZABLOKOWANY_LICENCYJNIE("zablokowany-licencyjnie")
}

internal data class CatalogModel(
    val id: String,
    val name: String,
    val license: String,
    val conditional: Boolean,
    val intake: IntakeStatus,
    val licenseVerified: Boolean,
    val sizeEstimateGb: Double?,
    val ramEstimateGb: Double?,
    // Do uzupelnienia przy intake wag; null = pobieranie zablokowane.
    val sourceRepo: String? = null,
    val fileName: String? = null,
    val sizeBytes: Long? = null,
    val sha256: String? = null
)

/** Lustro chatcore/catalog.py MODELS (audyt: test_model_manager.py). */
internal val MODEL_CATALOG = listOf(
    CatalogModel("deepseek-r1-distill-qwen-1.5b",
        "DeepSeek-R1-Distill-Qwen-1.5B", "MIT (karta wariantu do sprawdzenia)",
        conditional = true, IntakeStatus.PRZYGOTOWANY, false, null, null),
    CatalogModel("deepseek-r1-distill-qwen-7b",
        "DeepSeek-R1-Distill-Qwen-7B", "MIT (karta wariantu do sprawdzenia)",
        conditional = true, IntakeStatus.PRZYGOTOWANY, false, null, null),
    CatalogModel("deepseek-r1-distill-qwen-14b",
        "DeepSeek-R1-Distill-Qwen-14B", "MIT (karta wariantu do sprawdzenia)",
        conditional = true, IntakeStatus.PRZYGOTOWANY, false, null, null),
    CatalogModel("gemma-3-1b-it", "Gemma 3 1B IT",
        "Gemma Terms of Use (wagi)",
        conditional = true, IntakeStatus.PRZYGOTOWANY, false, null, null),
    CatalogModel("gemma-3-4b-it", "Gemma 3 4B IT",
        "Gemma Terms of Use (wagi)",
        conditional = true, IntakeStatus.PRZYGOTOWANY, false, null, null),
    CatalogModel("granite-4.0-micro", "Granite 4.0 Micro",
        "Apache-2.0 (kod i wagi, IBM)",
        conditional = false, IntakeStatus.PRZYGOTOWANY, true, 1.9, 3.0),
    CatalogModel("granite-4.0-tiny", "Granite 4.0 Tiny",
        "Apache-2.0 (kod i wagi, IBM)",
        conditional = false, IntakeStatus.PRZYGOTOWANY, true, 4.4, 6.0),
    CatalogModel("falcon-h1-0.5b", "Falcon-H1 0.5B",
        "NIEZWERYFIKOWANA (brak LICENSE w paczce)",
        conditional = true, IntakeStatus.PRZYGOTOWANY, false, null, null),
    CatalogModel("falcon-h1-1.5b", "Falcon-H1 1.5B",
        "NIEZWERYFIKOWANA (brak LICENSE w paczce)",
        conditional = true, IntakeStatus.PRZYGOTOWANY, false, null, null),
    CatalogModel("falcon-h1-3b", "Falcon-H1 3B",
        "NIEZWERYFIKOWANA (brak LICENSE w paczce)",
        conditional = true, IntakeStatus.PRZYGOTOWANY, false, null, null)
)

/** Powod blokady pobrania (klucz i18n) albo null. Fail-closed. */
internal fun downloadBlockerKey(model: CatalogModel): String? = when {
    model.conditional -> "karta.modele.blokada_warunkowy"
    !model.licenseVerified -> "karta.modele.blokada_licencja"
    model.intake != IntakeStatus.GOTOWY_DO_POBRANIA ->
        "karta.modele.blokada_intake"
    model.sourceRepo == null || model.fileName == null ||
        model.sizeBytes == null -> "karta.modele.blokada_intake"
    model.sha256 == null -> "karta.modele.blokada_sha"
    else -> null
}

internal enum class ModelState { ABSENT, PARTIAL, READY, UNVERIFIED }

internal class ModelFiles(context: Context) {
    private val dir = File(context.filesDir, "models").apply { mkdirs() }

    fun finalFile(model: CatalogModel) = File(dir, "${model.id}.gguf")
    fun partFile(model: CatalogModel) = File(dir, "${model.id}.gguf.part")

    fun state(model: CatalogModel): ModelState = when {
        finalFile(model).exists() ->
            if (model.sha256 != null) ModelState.READY
            else ModelState.UNVERIFIED
        partFile(model).exists() -> ModelState.PARTIAL
        else -> ModelState.ABSENT
    }

    fun partialBytes(model: CatalogModel): Long =
        partFile(model).let { if (it.exists()) it.length() else 0L }

    fun discardPartial(model: CatalogModel) {
        partFile(model).delete()
    }

    /** Weryfikacja SHA-256 .part i atomowa promocja. Fail-closed. */
    fun verifyAndPromote(model: CatalogModel): Boolean {
        val expected = model.sha256 ?: return false
        val part = partFile(model)
        if (!part.exists()) return false
        if (model.sizeBytes != null && part.length() != model.sizeBytes)
            return false
        if (sha256Hex(part) != expected) return false
        return part.renameTo(finalFile(model))
    }

    private fun sha256Hex(file: File): String {
        val digest = MessageDigest.getInstance("SHA-256")
        file.inputStream().use { input ->
            val buffer = ByteArray(1 shl 20)
            while (true) {
                val read = input.read(buffer)
                if (read < 0) break
                digest.update(buffer, 0, read)
            }
        }
        return digest.digest().joinToString("") { "%02x".format(it) }
    }
}

/**
 * Kontrakt pobierania wznawialnego: .part + naglowek Range od
 * rozmiaru czesciowego, token tylko w naglowku Authorization.
 * Wywolywany wylacznie, gdy downloadBlockerKey == null (po intake);
 * anulowanie zachowuje .part do wznowienia.
 */
internal class ResumableDownloader(
    private val files: ModelFiles,
    private val tokenStore: KeystoreTokenStore
) {
    @Volatile var cancelled: Boolean = false

    fun download(model: CatalogModel, url: String,
                 onProgress: (Long, Long) -> Unit): Boolean {
        require(downloadBlockerKey(model) == null) {
            "pobieranie zablokowane: intake niekompletny"
        }
        val part = files.partFile(model)
        val offset = if (part.exists()) part.length() else 0L
        val connection = URL(url).openConnection() as HttpURLConnection
        if (offset > 0) connection.setRequestProperty(
            "Range", "bytes=$offset-")
        tokenStore.getToken()?.let {
            connection.setRequestProperty("Authorization", "Bearer $it")
        }
        connection.connect()
        val expectedCode = if (offset > 0) 206 else 200
        if (connection.responseCode != expectedCode) return false
        connection.inputStream.use { input ->
            // append=true przy wznowieniu: doklejamy do .part.
            FileOutputStream(part, offset > 0).use { output ->
                val buffer = ByteArray(1 shl 16)
                var done = offset
                while (!cancelled) {
                    val read = input.read(buffer)
                    if (read < 0) break
                    output.write(buffer, 0, read)
                    done += read
                    onProgress(done, model.sizeBytes ?: done)
                }
            }
        }
        if (cancelled) return false
        return files.verifyAndPromote(model)
    }
}

/** Token HF w Android Keystore; na dysku tylko szyfrogram AES/GCM. */
internal class KeystoreTokenStore(context: Context) {
    private val file = File(context.filesDir, "hf_token.enc")

    private fun key(): SecretKey {
        val keyStore = KeyStore.getInstance("AndroidKeyStore")
            .apply { load(null) }
        (keyStore.getEntry(ALIAS, null) as? KeyStore.SecretKeyEntry)
            ?.let { return it.secretKey }
        val generator = KeyGenerator.getInstance(
            KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
        generator.init(
            KeyGenParameterSpec.Builder(
                ALIAS,
                KeyProperties.PURPOSE_ENCRYPT or
                    KeyProperties.PURPOSE_DECRYPT)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(
                    KeyProperties.ENCRYPTION_PADDING_NONE)
                .build())
        return generator.generateKey()
    }

    fun hasToken(): Boolean = file.exists()

    fun setToken(token: String) {
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.ENCRYPT_MODE, key())
        val body = cipher.doFinal(token.toByteArray(Charsets.UTF_8))
        val stored = Base64.encodeToString(cipher.iv, Base64.NO_WRAP) +
            ":" + Base64.encodeToString(body, Base64.NO_WRAP)
        file.writeText(stored)
    }

    fun getToken(): String? {
        if (!file.exists()) return null
        return try {
            val (ivPart, bodyPart) = file.readText().split(":", limit = 2)
            val cipher = Cipher.getInstance("AES/GCM/NoPadding")
            cipher.init(
                Cipher.DECRYPT_MODE, key(),
                GCMParameterSpec(128, Base64.decode(ivPart, Base64.NO_WRAP)))
            String(
                cipher.doFinal(Base64.decode(bodyPart, Base64.NO_WRAP)),
                Charsets.UTF_8)
        } catch (e: Exception) {
            null // uszkodzony szyfrogram = brak tokenu, nie awaria
        }
    }

    fun clear() {
        file.delete()
    }

    override fun toString(): String = "KeystoreTokenStore(token=***)"

    private companion object {
        const val ALIAS = "chatplus_hf_token"
    }
}

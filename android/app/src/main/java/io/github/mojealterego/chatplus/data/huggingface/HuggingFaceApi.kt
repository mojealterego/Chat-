package io.github.mojealterego.chatplus.data.huggingface

import io.github.mojealterego.chatplus.domain.model.GgufFile
import io.github.mojealterego.chatplus.domain.model.HfRepoId
import io.github.mojealterego.chatplus.domain.model.ModelDownloadRequestPolicy
import okhttp3.HttpUrl
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.toHttpUrlOrNull
import org.json.JSONArray
import org.json.JSONObject
import java.io.IOException
import java.util.concurrent.TimeUnit

data class HfModelFiles(
    val repositoryId: String,
    val resolvedRevision: String,
    val files: List<GgufFile>,
    val gated: Boolean
)

class HuggingFaceApi(
    private val tokenProvider: () -> String?,
    private val client: OkHttpClient = OkHttpClient.Builder()
        .connectTimeout(20, TimeUnit.SECONDS)
        .readTimeout(45, TimeUnit.SECONDS)
        .callTimeout(90, TimeUnit.SECONDS)
        .build()
) {
    fun listGgufFiles(repositoryId: String, revision: String = "main"): HfModelFiles {
        require(HfRepoId.isValid(repositoryId)) { "Enter a valid Hugging Face repository ID (owner/repository)." }
        require(revision.matches(Regex("^[A-Za-z0-9._/-]{1,128}$")) && !revision.contains("..")) {
            "The revision contains unsupported characters."
        }

        val token = tokenProvider()?.trim()?.takeIf(String::isNotEmpty)
        val metadataUrl = HttpUrl.Builder()
            .scheme("https").host("huggingface.co")
            .addPathSegments("api/models/$repositoryId/revision/$revision")
            .build()
        val metadata = executeJson(metadataUrl, token)
        val resolvedRevision = metadata.optString("sha").takeIf(String::isNotBlank)
            ?: throw IOException("Hugging Face did not return a commit revision.")
        if (ModelDownloadRequestPolicy.revisionTagOrNull(resolvedRevision) == null) {
            throw IOException("Hugging Face returned an invalid immutable model revision.")
        }
        val gatedValue = metadata.opt("gated")
        val gated = gatedValue != null && gatedValue != JSONObject.NULL && gatedValue != false

        val allFiles = mutableListOf<GgufFile>()
        var nextUrl: HttpUrl? = HttpUrl.Builder()
            .scheme("https").host("huggingface.co")
            .addPathSegments("api/models/$repositoryId/tree/$resolvedRevision")
            .addQueryParameter("recursive", "true")
            .addQueryParameter("expand", "true")
            .addQueryParameter("limit", "1000")
            .build()

        var pages = 0
        while (nextUrl != null) {
            pages += 1
            if (pages > MAX_TREE_PAGES) throw IOException("The model repository contains too many file pages.")
            val response = execute(nextUrl, token)
            val nextPage = try {
                val array = JSONArray(response.body?.string().orEmpty())
                for (index in 0 until array.length()) {
                    val entry = array.optJSONObject(index) ?: continue
                    val path = entry.optString("path")
                    if (entry.optString("type").equals("directory", ignoreCase = true)) continue
                    if (!path.endsWith(".gguf", ignoreCase = true)) continue
                    val size = entry.optLong("size", -1L).takeIf { it >= 0L } ?: -1L
                    val sha256 = entry.optJSONObject("lfs")?.optString("sha256")?.takeIf {
                        it.matches(Regex("(?i)^[a-f0-9]{64}$"))
                    }
                    runCatching { GgufFile.fromHub(path, size, sha256) }
                        .getOrNull()?.let(allFiles::add)
                }
                parseNextLink(response.header("Link"))
            } catch (error: Exception) {
                if (error is IOException) throw error
                throw IOException("Hugging Face returned an invalid repository file list.", error)
            } finally {
                response.close()
            }
            nextUrl = nextPage
        }

        return HfModelFiles(
            repositoryId = repositoryId,
            resolvedRevision = resolvedRevision,
            files = allFiles.distinctBy { it.path }.sortedWith(
                compareBy<GgufFile> { it.quantization == "UNKNOWN" }
                    .thenBy { it.quantization }
                    .thenBy { it.sizeBytes }
            ),
            gated = gated
        )
    }

    private fun executeJson(url: HttpUrl, token: String?): JSONObject {
        val response = execute(url, token)
        return try {
            JSONObject(response.body?.string().orEmpty())
        } catch (error: Exception) {
            throw IOException("Hugging Face returned invalid model metadata.", error)
        } finally {
            response.close()
        }
    }

    private fun execute(url: HttpUrl, token: String?): okhttp3.Response {
        val request = Request.Builder()
            .url(url)
            .header("Accept", "application/json")
            .apply { if (!token.isNullOrBlank()) header("Authorization", "Bearer $token") }
            .get().build()
        val response = client.newCall(request).execute()
        if (!response.isSuccessful) {
            val status = response.code
            response.close()
            val message = when (status) {
                401, 403 -> "Hugging Face access denied. Check the read token and repository access."
                404 -> "Repository or revision not found, or the model is private."
                429 -> "Hugging Face rate limit reached. Try again later."
                else -> "Hugging Face request failed (HTTP $status)."
            }
            throw IOException(message)
        }
        return response
    }

    private fun parseNextLink(header: String?): HttpUrl? {
        if (header.isNullOrBlank()) return null
        val next = header.split(',').firstOrNull {
            it.contains("rel=\"next\"", ignoreCase = true) || it.contains("rel=next", ignoreCase = true)
        } ?: return null
        val rawUrl = Regex("<([^>]+)>").find(next)?.groupValues?.getOrNull(1) ?: return null
        val absoluteUrl = if (rawUrl.startsWith("/")) "https://huggingface.co$rawUrl" else rawUrl
        val parsed = absoluteUrl.toHttpUrlOrNull() ?: return null
        if (parsed.scheme != "https" || parsed.host != "huggingface.co") {
            throw IOException("Hugging Face returned an unsafe pagination URL.")
        }
        return parsed
    }

    companion object {
        private const val MAX_TREE_PAGES = 100
    }
}

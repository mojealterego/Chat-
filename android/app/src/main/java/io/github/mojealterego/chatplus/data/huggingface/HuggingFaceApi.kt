package io.github.mojealterego.chatplus.data.huggingface

import io.github.mojealterego.chatplus.domain.model.GgufFile
import io.github.mojealterego.chatplus.domain.model.HfRepoId
import io.github.mojealterego.chatplus.domain.model.ModelDownloadRequestPolicy
import okhttp3.HttpUrl
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import okhttp3.toHttpUrl
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.io.IOException
import java.nio.ByteBuffer
import java.nio.charset.CharacterCodingException
import java.nio.charset.CodingErrorAction
import java.nio.charset.StandardCharsets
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
    private val httpClient = client.newBuilder()
        .followRedirects(false)
        .followSslRedirects(false)
        .build()

    fun listGgufFiles(repositoryId: String, revision: String = "main"): HfModelFiles {
        require(HfRepoId.isValid(repositoryId)) {
            "Enter a valid Hugging Face repository ID (owner/repository)."
        }
        require(isValidRevisionSelector(revision)) {
            "The revision contains unsupported characters or path segments."
        }

        val token = tokenProvider()?.trim()?.takeIf(String::isNotEmpty)
        val metadataUrl = HttpUrl.Builder()
            .scheme("https").host(HUGGING_FACE_HOST)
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
        val treeUrl = HttpUrl.Builder()
            .scheme("https").host(HUGGING_FACE_HOST)
            .addPathSegments("api/models/$repositoryId/tree/$resolvedRevision")
            .addQueryParameter("recursive", "true")
            .addQueryParameter("expand", "true")
            .addQueryParameter("limit", PAGE_SIZE.toString())
            .build()

        val filesByPath = LinkedHashMap<String, GgufFile>()
        val visitedPages = HashSet<String>()
        var nextUrl: HttpUrl? = treeUrl
        var pages = 0

        while (nextUrl != null) {
            val pageUrl = nextUrl
            if (!visitedPages.add(pageUrl.toString())) {
                throw IOException("Hugging Face repeated a repository tree page.")
            }
            pages += 1
            if (pages > MAX_TREE_PAGES) {
                throw IOException("The model repository contains too many file pages.")
            }

            val response = execute(pageUrl, token)
            val nextPage = try {
                val array = parseTreeBody(readBody(response))
                for (index in 0 until array.length()) {
                    val entry = array.optJSONObject(index) ?: continue
                    if (entry.optString("type").equals("directory", ignoreCase = true)) continue

                    val path = entry.optString("path")
                    if (!path.endsWith(".gguf", ignoreCase = true)) continue

                    val size = readSize(entry)
                    val sha256 = entry.optJSONObject("lfs")?.optString("sha256")?.takeIf {
                        SHA256_PATTERN.matches(it)
                    }?.lowercase()
                    val file = runCatching { GgufFile.fromHub(path, size, sha256) }
                        .getOrNull() ?: continue

                    if (ModelDownloadRequestPolicy.validationError(
                            repositoryId = repositoryId,
                            resolvedRevision = resolvedRevision,
                            modelPath = file.path,
                            expectedSizeBytes = file.sizeBytes,
                            expectedSha256 = file.sha256
                        ) != null
                    ) {
                        continue
                    }

                    val previous = filesByPath[file.path]
                    if (previous == null) {
                        if (filesByPath.size >= MAX_GGUF_FILES) {
                            throw IOException("The model repository contains too many GGUF files.")
                        }
                        filesByPath[file.path] = file
                    } else if (previous != file) {
                        throw IOException("Hugging Face returned conflicting metadata for " + file.path + ".")
                    }
                }
                parseNextLink(response.header("Link"), treeUrl.encodedPath)
            } catch (error: IOException) {
                throw error
            } catch (error: Exception) {
                throw IOException("Hugging Face returned an invalid repository file list.", error)
            } finally {
                response.close()
            }
            nextUrl = nextPage
        }

        return HfModelFiles(
            repositoryId = repositoryId,
            resolvedRevision = resolvedRevision,
            files = filesByPath.values.sortedWith(
                compareBy<GgufFile> { it.quantization == "UNKNOWN" }
                    .thenBy { it.quantization }
                    .thenBy { it.sizeBytes }
                    .thenBy { it.path }
            ),
            gated = gated
        )
    }

    private fun isValidRevisionSelector(revision: String): Boolean =
        revision.matches(REVISION_PATTERN) &&
            revision.split('/').none { it.isBlank() || it == "." || it == ".." } &&
            !revision.contains("..")

    private fun executeJson(url: HttpUrl, token: String?): JSONObject {
        val response = execute(url, token)
        return try {
            JSONObject(readBody(response))
        } catch (error: IOException) {
            throw error
        } catch (error: Exception) {
            throw IOException("Hugging Face returned invalid model metadata.", error)
        } finally {
            response.close()
        }
    }

    private fun execute(url: HttpUrl, token: String?): Response {
        val request = Request.Builder()
            .url(url)
            .header("Accept", "application/json")
            .apply { if (!token.isNullOrBlank()) header("Authorization", "Bearer $token") }
            .get()
            .build()
        val response = try {
            httpClient.newCall(request).execute()
        } catch (error: IOException) {
            throw IOException("Hugging Face network request failed: " + (error.message ?: "I/O error") + ".", error)
        }

        val finalUrl = response.request.url
        if (finalUrl.scheme != "https" || finalUrl.host != HUGGING_FACE_HOST || finalUrl.port != 443) {
            response.close()
            throw IOException("Hugging Face redirected the request outside its trusted HTTPS origin.")
        }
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

    private fun readBody(response: Response): String {
        val body = response.body
            ?: throw IOException("Hugging Face returned an empty response body.")
        val declaredLength = body.contentLength()
        if (declaredLength > MAX_JSON_BODY_BYTES) {
            throw IOException("Hugging Face JSON response exceeds the permitted size.")
        }

        val output = ByteArrayOutputStream(
            if (declaredLength in 0..MAX_JSON_BODY_BYTES.toLong()) declaredLength.toInt() else INITIAL_BUFFER_BYTES
        )
        body.byteStream().use { input ->
            val buffer = ByteArray(STREAM_BUFFER_BYTES)
            var total = 0
            while (true) {
                val count = input.read(buffer)
                if (count < 0) break
                if (count == 0) continue
                if (count > MAX_JSON_BODY_BYTES - total) {
                    throw IOException("Hugging Face JSON response exceeds the permitted size.")
                }
                output.write(buffer, 0, count)
                total += count
            }
        }

        if (declaredLength >= 0L && total.toLong() != declaredLength) {
            throw IOException("Hugging Face JSON response length does not match Content-Length.")
        }

        return try {
            StandardCharsets.UTF_8.newDecoder()
                .onMalformedInput(CodingErrorAction.REPORT)
                .onUnmappableCharacter(CodingErrorAction.REPORT)
                .decode(ByteBuffer.wrap(output.toByteArray()))
                .toString()
        } catch (error: CharacterCodingException) {
            throw IOException("Hugging Face returned invalid UTF-8 JSON.", error)
        }
    }

    private fun parseTreeBody(body: String): JSONArray = try {
        JSONArray(body)
    } catch (error: Exception) {
        throw IOException("Hugging Face returned malformed repository tree JSON.", error)
    }

    private fun readSize(entry: JSONObject): Long {
        val raw = entry.opt("size")
        if (raw == null || raw == JSONObject.NULL) return UNKNOWN_FILE_SIZE
        val parsed = when (raw) {
            is Number -> raw.toString().toLongOrNull()
            is String -> raw.toLongOrNull()
            else -> null
        }
        return parsed?.takeIf { it >= 0L } ?: UNKNOWN_FILE_SIZE
    }

    private fun parseNextLink(header: String?, expectedPath: String): HttpUrl? {
        if (header.isNullOrBlank()) return null

        var nextUrl: HttpUrl? = null
        for (linkValue in splitLinkHeader(header)) {
            val match = LINK_VALUE_PATTERN.matchEntire(linkValue)
                ?: throw IOException("Hugging Face returned a malformed pagination Link header.")
            val parameters = match.groupValues[2]
            val relationMatch = REL_PATTERN.find(parameters) ?: continue
            val relation = sequenceOf(
                relationMatch.groupValues[1],
                relationMatch.groupValues[2],
                relationMatch.groupValues[3]
            ).firstOrNull { it.isNotEmpty() }.orEmpty()
            val relations = relation.split(RELATION_SEPARATOR).filter { it.isNotEmpty() }.map { it.lowercase() }
            if ("next" !in relations) continue
            if (nextUrl != null) {
                throw IOException("Hugging Face returned more than one next-page link.")
            }

            val rawUrl = match.groupValues[1]
            val parsed = BASE_URL.resolve(rawUrl)
                ?: throw IOException("Hugging Face returned an invalid pagination URL.")
            if (parsed.scheme != "https" || parsed.host != HUGGING_FACE_HOST ||
                parsed.port != 443 || parsed.username.isNotEmpty() || parsed.password.isNotEmpty() ||
                parsed.encodedPath != expectedPath || parsed.fragment != null
            ) {
                throw IOException("Hugging Face returned an unsafe pagination URL.")
            }
            nextUrl = parsed
        }
        return nextUrl
    }

    private fun splitLinkHeader(header: String): List<String> {
        if (header.length > MAX_LINK_HEADER_CHARS) {
            throw IOException("Hugging Face pagination Link header exceeds the permitted size.")
        }
        val values = ArrayList<String>()
        var start = 0
        var inAngleBrackets = false
        var inQuotes = false
        var escaped = false

        for (index in header.indices) {
            val character = header[index]
            if (inQuotes && escaped) {
                escaped = false
                continue
            }
            if (inQuotes && character == '\\') {
                escaped = true
                continue
            }
            when (character) {
                '<' -> if (!inQuotes) {
                    if (inAngleBrackets) throw IOException("Malformed pagination Link header.")
                    inAngleBrackets = true
                }
                '>' -> if (!inQuotes) {
                    if (!inAngleBrackets) throw IOException("Malformed pagination Link header.")
                    inAngleBrackets = false
                }
                '"' -> if (!inAngleBrackets) inQuotes = !inQuotes
                ',' -> if (!inAngleBrackets && !inQuotes) {
                    val value = header.substring(start, index).trim()
                    if (value.isEmpty()) throw IOException("Malformed pagination Link header.")
                    values.add(value)
                    start = index + 1
                }
            }
        }
        if (inAngleBrackets || inQuotes || escaped) {
            throw IOException("Malformed pagination Link header.")
        }
        val tail = header.substring(start).trim()
        if (tail.isEmpty()) throw IOException("Malformed pagination Link header.")
        values.add(tail)
        return values
    }

    companion object {
        private const val HUGGING_FACE_HOST = "huggingface.co"
        private const val PAGE_SIZE = 1000
        private const val MAX_TREE_PAGES = 100
        private const val MAX_GGUF_FILES = 20_000
        private const val MAX_JSON_BODY_BYTES = 4 * 1024 * 1024
        private const val MAX_LINK_HEADER_CHARS = 16 * 1024
        private const val INITIAL_BUFFER_BYTES = 8 * 1024
        private const val STREAM_BUFFER_BYTES = 16 * 1024
        private const val UNKNOWN_FILE_SIZE = -1L
        private val REVISION_PATTERN = Regex("^[A-Za-z0-9._/-]{1,128}$")
        private val SHA256_PATTERN = Regex("(?i)^[a-f0-9]{64}$")
        private val REL_PATTERN = Regex(
            """(?:^|;)\s*rel\s*=\s*(?:"([^"]*)"|'([^']*)'|([^;\s]+))""",
            RegexOption.IGNORE_CASE
        )
        private val LINK_VALUE_PATTERN = Regex("""^\s*<([^>]+)>(.*)$""", RegexOption.DOT_MATCHES_ALL)
        private val RELATION_SEPARATOR = Regex("\\s+")
        private val BASE_URL = "https://$HUGGING_FACE_HOST/".toHttpUrl()
    }
}

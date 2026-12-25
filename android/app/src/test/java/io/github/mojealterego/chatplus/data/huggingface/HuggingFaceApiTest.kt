package io.github.mojealterego.chatplus.data.huggingface

import okhttp3.Interceptor
import okhttp3.MediaType
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Protocol
import okhttp3.Request
import okhttp3.Response
import okhttp3.ResponseBody
import okhttp3.ResponseBody.Companion.toResponseBody
import okio.Buffer
import okio.BufferedSource
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.IOException

class HuggingFaceApiTest {
    @Test
    fun loadsGgufFilesAcrossValidatedPaginationAndKeepsBearerTokenOnTrustedOrigin() {
        val revision = "a".repeat(40)
        val digest = "b".repeat(64)
        val treePath = "/api/models/owner/model/tree/$revision"
        val requests = ArrayList<Request>()
        val link = "<https://huggingface.co$treePath?cursor=page2>; title=\"second, page\"; rel=\"next\", " +
            "<https://huggingface.co$treePath?cursor=last>; rel=\"last\""

        val client = fakeClient { request ->
            requests.add(request)
            when {
                request.url.encodedPath.endsWith("/revision/main") ->
                    jsonResponse(request, 200, """{"sha":"$revision","gated":"manual"}""")
                request.url.encodedPath == treePath && request.url.queryParameter("cursor") == null ->
                    jsonResponse(
                        request,
                        200,
                        """[{"path":"Q4_K_M/model-Q4_K_M.gguf","type":"file","size":1024,"lfs":{"sha256":"$digest"}}]""",
                        "Link" to link
                    )
                request.url.encodedPath == treePath && request.url.queryParameter("cursor") == "page2" ->
                    jsonResponse(
                        request,
                        200,
                        """[{"path":"model-F16.gguf","type":"file","size":2048}]"""
                    )
                else -> throw AssertionError("Unexpected local HTTP request: " + request.url)
            }
        }

        val result = HuggingFaceApi({ "  hf_test_token  " }, client).listGgufFiles("owner/model")

        assertEquals(revision, result.resolvedRevision)
        assertTrue(result.gated)
        assertEquals(2, result.files.size)
        assertEquals(
            listOf("model-F16.gguf", "model-Q4_K_M.gguf"),
            result.files.map { it.path.substringAfterLast('/') }
        )
        assertNull(result.files.first { it.path.endsWith("model-F16.gguf") }.sha256)
        assertEquals(digest, result.files.first { it.path.endsWith("model-Q4_K_M.gguf") }.sha256)
        assertEquals(3, requests.size)
        requests.forEach { request ->
            assertEquals("https", request.url.scheme)
            assertEquals("huggingface.co", request.url.host)
            assertEquals("Bearer hf_test_token", request.header("Authorization"))
            assertEquals("application/json", request.header("Accept"))
        }
    }

    @Test
    fun rejectsPaginationLinksOutsideTheHuggingFaceOriginBeforeFollowingThem() {
        val revision = "a".repeat(40)
        val treePath = "/api/models/owner/model/tree/$revision"
        val requests = ArrayList<Request>()
        val client = fakeClient { request ->
            requests.add(request)
            when {
                request.url.encodedPath.endsWith("/revision/main") ->
                    jsonResponse(request, 200, """{"sha":"$revision"}""")
                else -> jsonResponse(
                    request,
                    200,
                    "[]",
                    "Link" to "<https://attacker.example/steal?cursor=2>; rel=\"next\""
                )
            }
        }

        val error = captureIOException {
            HuggingFaceApi({ "hf_test_token" }, client).listGgufFiles("owner/model")
        }

        assertTrue(error.message.orEmpty().contains("unsafe pagination URL"))
        assertEquals(2, requests.size)
        assertEquals(treePath, requests.last().url.encodedPath)
    }

    @Test
    fun detectsRepeatedPaginationPagesInsteadOfLoopingUntilThePageLimit() {
        val revision = "a".repeat(40)
        val treePath = "/api/models/owner/model/tree/$revision"
        val requests = ArrayList<Request>()
        val client = fakeClient { request ->
            requests.add(request)
            when {
                request.url.encodedPath.endsWith("/revision/main") ->
                    jsonResponse(request, 200, """{"sha":"$revision"}""")
                else -> {
                    val query = request.url.encodedQuery.orEmpty()
                    jsonResponse(
                        request,
                        200,
                        "[]",
                        "Link" to "<https://huggingface.co$treePath?$query>; rel=\"next\""
                    )
                }
            }
        }

        val error = captureIOException {
            HuggingFaceApi({ null }, client).listGgufFiles("owner/model")
        }

        assertTrue(error.message.orEmpty().contains("repeated a repository tree page"))
        assertEquals(2, requests.size)
    }

    @Test
    fun rejectsAmbiguousRevisionPathSegmentsBeforeMakingNetworkRequests() {
        val requests = ArrayList<Request>()
        val client = fakeClient { request ->
            requests.add(request)
            jsonResponse(request, 200, """{"sha":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}""")
        }
        val invalidRevisions = listOf(
            "/main",
            "main/",
            "main//branch",
            "./main",
            "main/../branch",
            "main/./branch"
        )

        invalidRevisions.forEach { revision ->
            var rejected = false
            try {
                HuggingFaceApi({ null }, client).listGgufFiles("owner/model", revision)
            } catch (_: IllegalArgumentException) {
                rejected = true
            }
            assertTrue("Expected invalid revision to be rejected: $revision", rejected)
        }
        assertTrue(requests.isEmpty())
    }

    @Test
    fun rejectsInvalidResolvedRevisionBeforeRequestingTheTree() {
        val requests = ArrayList<Request>()
        val client = fakeClient { request ->
            requests.add(request)
            jsonResponse(request, 200, """{"sha":"main"}""")
        }

        val error = captureIOException {
            HuggingFaceApi({ null }, client).listGgufFiles("owner/model")
        }

        assertTrue(error.message.orEmpty().contains("invalid immutable model revision"))
        assertEquals(1, requests.size)
    }

    @Test
    fun rejectsOversizedJsonResponseBeforeParsingIt() {
        val client = fakeClient { request ->
            jsonResponse(request, 200, "{}", bodyOverride = oversizedBody())
        }

        val error = captureIOException {
            HuggingFaceApi({ null }, client).listGgufFiles("owner/model")
        }

        assertTrue(error.message.orEmpty().contains("exceeds the permitted size"))
    }

    @Test
    fun refusesRedirectsWithoutRequestingTheRedirectTarget() {
        val requests = ArrayList<Request>()
        val client = fakeClient { request ->
            requests.add(request)
            Response.Builder()
                .request(request)
                .protocol(Protocol.HTTP_1_1)
                .code(302)
                .message("Found")
                .header("Location", "https://attacker.example/collect")
                .body("redirect".toResponseBody(JSON_MEDIA_TYPE))
                .build()
        }

        val error = captureIOException {
            HuggingFaceApi({ "hf_test_token" }, client).listGgufFiles("owner/model")
        }

        assertTrue(error.message.orEmpty().contains("HTTP 302"))
        assertEquals(1, requests.size)
        assertEquals("huggingface.co", requests.single().url.host)
    }

    @Test
    fun rejectsTruncatedJsonBodyWhenContentLengthDoesNotMatch() {
        val client = fakeClient { request ->
            jsonResponse(request, 200, "{}", bodyOverride = truncatedBody())
        }

        val error = captureIOException {
            HuggingFaceApi({ null }, client).listGgufFiles("owner/model")
        }

        assertTrue(error.message.orEmpty().contains("does not match Content-Length"))
    }

    @Test
    fun mapsAuthenticationNotFoundAndRateLimitStatusesToSafeMessages() {
        val expectedMessages = mapOf(
            401 to "access denied",
            403 to "access denied",
            404 to "not found",
            429 to "rate limit"
        )
        expectedMessages.forEach { (status, expected) ->
            val client = fakeClient { request ->
                jsonResponse(request, status, """{"error":"private detail must not be surfaced"}""")
            }
            val error = captureIOException {
                HuggingFaceApi({ null }, client).listGgufFiles("owner/model")
            }
            assertTrue("Unexpected safe message for HTTP $status", error.message.orEmpty().contains(expected))
            assertFalse(error.message.orEmpty().contains("private detail"))
        }
    }

    @Test
    fun rejectsConflictingDuplicateFileMetadataAcrossPages() {
        val revision = "a".repeat(40)
        val treePath = "/api/models/owner/model/tree/$revision"
        val digestA = "b".repeat(64)
        val digestB = "c".repeat(64)
        val client = fakeClient { request ->
            when {
                request.url.encodedPath.endsWith("/revision/main") ->
                    jsonResponse(request, 200, """{"sha":"$revision"}""")
                request.url.queryParameter("cursor") == null ->
                    jsonResponse(
                        request,
                        200,
                        """[{"path":"model-Q4_K_M.gguf","type":"file","size":1024,"lfs":{"sha256":"$digestA"}}]""",
                        "Link" to "<https://huggingface.co$treePath?cursor=2>; rel=\"next\""
                    )
                else -> jsonResponse(
                    request,
                    200,
                    """[{"path":"model-Q4_K_M.gguf","type":"file","size":2048,"lfs":{"sha256":"$digestB"}}]"""
                )
            }
        }

        val error = captureIOException {
            HuggingFaceApi({ null }, client).listGgufFiles("owner/model")
        }

        assertTrue(error.message.orEmpty().contains("conflicting metadata"))
    }

    private fun fakeClient(handler: (Request) -> Response): OkHttpClient =
        OkHttpClient.Builder()
            .addInterceptor(Interceptor { chain -> handler(chain.request()) })
            .build()

    private fun jsonResponse(
        request: Request,
        status: Int,
        body: String,
        header: Pair<String, String>? = null,
        bodyOverride: ResponseBody? = null
    ): Response {
        val builder = Response.Builder()
            .request(request)
            .protocol(Protocol.HTTP_1_1)
            .code(status)
            .message(if (status in 200..299) "OK" else "ERROR")
            .body(bodyOverride ?: body.toResponseBody(JSON_MEDIA_TYPE))
        if (header != null) builder.header(header.first, header.second)
        return builder.build()
    }

    private fun oversizedBody(): ResponseBody = object : ResponseBody() {
        override fun contentType(): MediaType = JSON_MEDIA_TYPE
        override fun contentLength(): Long = (4L * 1024L * 1024L) + 1L
        override fun source(): BufferedSource = Buffer().writeUtf8("{}")
    }

    private fun truncatedBody(): ResponseBody = object : ResponseBody() {
        override fun contentType(): MediaType = JSON_MEDIA_TYPE
        override fun contentLength(): Long = 10L
        override fun source(): BufferedSource = Buffer().writeUtf8("{}")
    }

    private fun captureIOException(block: () -> Unit): IOException {
        try {
            block()
        } catch (error: IOException) {
            return error
        }
        throw AssertionError("Expected IOException")
    }

    companion object {
        private val JSON_MEDIA_TYPE = "application/json".toMediaType()
    }
}

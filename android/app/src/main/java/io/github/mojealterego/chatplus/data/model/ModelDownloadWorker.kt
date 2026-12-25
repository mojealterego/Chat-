package io.github.mojealterego.chatplus.data.model

import android.app.NotificationChannel
import android.app.NotificationManager
import android.content.Context
import android.content.pm.ServiceInfo
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.work.BackoffPolicy
import androidx.work.Constraints
import androidx.work.CoroutineWorker
import androidx.work.Data
import androidx.work.ExistingWorkPolicy
import androidx.work.ForegroundInfo
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.WorkerParameters
import androidx.work.workDataOf
import io.github.mojealterego.chatplus.R
import io.github.mojealterego.chatplus.data.security.HuggingFaceTokenVault
import io.github.mojealterego.chatplus.domain.model.GgufFile
import io.github.mojealterego.chatplus.domain.model.ModelDownloadPolicy
import io.github.mojealterego.chatplus.domain.model.ModelDownloadRequestPolicy
import io.github.mojealterego.chatplus.domain.model.ResumeDecision
import okhttp3.HttpUrl
import okhttp3.OkHttpClient
import okhttp3.Request
import java.io.File
import java.io.IOException
import java.nio.ByteBuffer
import java.nio.channels.FileChannel
import java.nio.file.Files
import java.nio.file.LinkOption
import java.nio.file.OpenOption
import java.nio.file.StandardOpenOption
import java.security.MessageDigest
import java.util.concurrent.TimeUnit

class ModelDownloadWorker(appContext: Context, params: WorkerParameters) : CoroutineWorker(appContext, params) {
    private val client = OkHttpClient.Builder()
        .connectTimeout(30, TimeUnit.SECONDS)
        .readTimeout(60, TimeUnit.SECONDS)
        .build()

    override suspend fun doWork(): Result {
        val repository = inputData.getString(KEY_REPOSITORY) ?: return failure("Missing repository ID.")
        val revision = inputData.getString(KEY_REVISION) ?: return failure("Missing model revision.")
        val path = inputData.getString(KEY_PATH) ?: return failure("Missing GGUF file path.")
        val expectedSize = inputData.getLong(KEY_SIZE, -1L)
        val expectedSha = inputData.getString(KEY_SHA256)?.lowercase()

        ModelDownloadRequestPolicy.validationError(
            repositoryId = repository,
            resolvedRevision = revision,
            modelPath = path,
            expectedSizeBytes = expectedSize,
            expectedSha256 = expectedSha
        )?.let { return failure(it) }

        return try {
            setForeground(createForegroundInfo("Preparing ${path.substringAfterLast('/')}"))
            download(repository, revision, path, expectedSize, expectedSha)
        } catch (error: SecurityException) {
            failure(error.message ?: "Model download was denied.")
        } catch (error: IOException) {
            if (runAttemptCount < MAX_RETRIES && !isStopped) Result.retry()
            else failure(error.message ?: "Model download failed.")
        } catch (error: Exception) {
            failure(error.message ?: "Unexpected model download failure.")
        }
    }

    private suspend fun download(repository: String, revision: String, path: String, expectedSize: Long, expectedSha: String?): Result {
        val modelDirectory = ModelStorage.repositoryDirectory(applicationContext, repository)
        val destination = ModelStorageSafety.resolveDestination(modelDirectory, path)
        val destinationParent = destination.parentFile ?: throw IOException("Invalid model destination.")
        if (!destinationParent.exists() && !destinationParent.mkdirs()) {
            throw IOException("Cannot create the model subdirectory.")
        }
        val revalidatedDestination = ModelStorageSafety.resolveDestination(modelDirectory, path)
        if (revalidatedDestination != destination) {
            throw IOException("Model destination changed during directory preparation.")
        }
        val partial = ModelPartialFile.forRevision(destination, revision)

        val installedIsRegular = Files.isRegularFile(destination.toPath(), LinkOption.NOFOLLOW_LINKS)
        val installedSha256 = if (installedIsRegular && !expectedSha.isNullOrBlank()) {
            sha256(destination)
        } else {
            null
        }
        if (ModelDownloadPolicy.canReuseInstalledModel(
                isRegularFile = installedIsRegular,
                expectedSizeBytes = expectedSize,
                actualSizeBytes = if (installedIsRegular) destination.length() else 0L,
                expectedSha256 = expectedSha,
                actualSha256 = installedSha256
            )
        ) {
            return Result.success(
                workDataOf(
                    KEY_RESULT_PATH to destination.absolutePath,
                    KEY_RESULT_SHA256 to installedSha256,
                    KEY_RESULT_SIZE to destination.length()
                )
            )
        }
        var partialBytes = ModelPartialFile.sizeOrZero(partial)
        if (expectedSize > 0L && partialBytes > expectedSize) {
            if (!partial.delete()) throw IOException("Cannot reset an oversized partial download.")
            partialBytes = 0L
        }
        if (!ModelDownloadPolicy.hasEnoughStorage(modelDirectory.usableSpace, expectedSize.coerceAtLeast(0L), partialBytes)) {
            throw IOException("Not enough free storage for this GGUF model.")
        }
        if (expectedSize > 0L && partialBytes == expectedSize) {
            val actualSha = sha256(partial)
            if (!expectedSha.isNullOrBlank() && !actualSha.equals(expectedSha, ignoreCase = true)) {
                partial.delete()
                return failure("SHA-256 verification failed. The partial file was discarded.")
            }
            ModelFileFinalizer.replaceVerifiedPartial(partial, destination)
            ModelPartialFile.deleteStalePartials(destination)
            return Result.success(workDataOf(
                KEY_RESULT_PATH to destination.absolutePath,
                KEY_RESULT_SHA256 to actualSha,
                KEY_RESULT_SIZE to destination.length()
            ))
        }
        val safeName = destination.name

        val url = HttpUrl.Builder()
            .scheme("https").host("huggingface.co")
            .addPathSegments("$repository/resolve/$revision/$path")
            .addQueryParameter("download", "true")
            .build()

        val token = HuggingFaceTokenVault(applicationContext).read()
        var offset = partialBytes
        val requestBuilder = Request.Builder()
            .url(url)
            .header("Accept-Encoding", "identity")
            .apply { if (!token.isNullOrBlank()) header("Authorization", "Bearer $token") }
        if (offset > 0L) requestBuilder.header("Range", "bytes=$offset-")

        client.newCall(requestBuilder.get().build()).execute().use { response ->
            if (response.code == 401 || response.code == 403) {
                throw SecurityException("Hugging Face denied access. Check the read token or model license acceptance.")
            }
            if (response.code == 416) {
                if (partial.exists() && !partial.delete()) {
                    throw IOException("Cannot discard the model partial rejected by the server.")
                }
                throw IOException("The saved model range is no longer valid; partial data was reset.")
            }
            if (!response.isSuccessful) throw IOException("Hugging Face download failed (HTTP ${response.code}).")
            var expectedResponseBytes: Long? = null
            var totalBytesFromRange: Long? = null
            when (val decision = ModelDownloadPolicy.decideResume(offset, response.code, response.header("Content-Range"))) {
                is ResumeDecision.Append -> {
                    offset = decision.offsetBytes
                    expectedResponseBytes = decision.responseBytes
                    totalBytesFromRange = decision.totalBytes
                }
                ResumeDecision.Restart -> {
                    if (!partial.delete()) throw IOException("Cannot restart the partial model download.")
                    offset = 0L
                }
                is ResumeDecision.Reject -> throw IOException(decision.reason)
            }

            val requiredResponseBytes = expectedResponseBytes
            val declaredTotalBytes = totalBytesFromRange
            val body = response.body ?: throw IOException("Hugging Face returned an empty download.")
            if (requiredResponseBytes != null && declaredTotalBytes == null && expectedSize <= 0L) {
                if (partial.exists() && !partial.delete()) {
                    throw IOException("Cannot discard an unbounded partial model download.")
                }
                throw IOException("Cannot safely finalize a partial response without a known model size.")
            }
            if (declaredTotalBytes != null && expectedSize > 0L && declaredTotalBytes != expectedSize) {
                throw IOException("Content-Range total does not match the Hugging Face model metadata.")
            }

            val responseContentLength = body.contentLength()
            if (requiredResponseBytes != null && responseContentLength >= 0L &&
                responseContentLength != requiredResponseBytes
            ) {
                throw IOException("HTTP body length does not match the declared Content-Range.")
            }
            val total = when {
                expectedSize > 0L -> expectedSize
                declaredTotalBytes != null -> declaredTotalBytes
                responseContentLength >= 0L -> try {
                    Math.addExact(offset, responseContentLength)
                } catch (_: ArithmeticException) {
                    throw IOException("Model download size exceeds the supported range.")
                }
                else -> -1L
            }
            if (total > 0L && !ModelDownloadPolicy.hasEnoughStorage(
                    modelDirectory.usableSpace,
                    total,
                    offset
                )
            ) {
                throw IOException("Not enough free storage for the complete GGUF model.")
            }
            body.byteStream().use { input ->
                ModelPartialFile.openForWrite(partial, append = offset > 0L, expectedExistingBytes = offset)
                    .buffered(256 * 1024).use { output ->
                    val buffer = ByteArray(256 * 1024)
                    var downloaded = offset
                    var bytesReceivedFromResponse = 0L
                    var lastProgress = 0L
                    while (true) {
                        if (isStopped) throw IOException("Download was stopped.")
                        val count = input.read(buffer)
                        if (count < 0) break
                        if (requiredResponseBytes != null &&
                            count.toLong() > requiredResponseBytes - bytesReceivedFromResponse
                        ) {
                            throw IOException("HTTP body exceeded the declared Content-Range length.")
                        }
                        output.write(buffer, 0, count)
                        bytesReceivedFromResponse += count
                        downloaded += count
                        if (downloaded - lastProgress >= PROGRESS_INTERVAL_BYTES) {
                            lastProgress = downloaded
                            val percent = if (total > 0L) ((downloaded.toDouble() / total.toDouble()) * 100.0).toInt().coerceIn(0, 100) else 0
                            setProgress(workDataOf(KEY_PROGRESS to percent, KEY_DOWNLOADED to downloaded, KEY_SIZE to total))
                            setForeground(createForegroundInfo("Downloading $safeName — $percent%"))
                        }
                    }
                    output.flush()
                    if (requiredResponseBytes != null &&
                        bytesReceivedFromResponse != requiredResponseBytes
                    ) {
                        throw IOException(
                            "Partial response incomplete: received $bytesReceivedFromResponse of $requiredResponseBytes bytes."
                        )
                    }
                    if (declaredTotalBytes != null && downloaded != declaredTotalBytes) {
                        throw IOException(
                            "Download incomplete: received $downloaded of $declaredTotalBytes declared bytes."
                        )
                    }
                    if (total > 0L && downloaded != total) {
                        throw IOException("Download incomplete: received $downloaded of $total bytes.")
                    }
                }
            }
        }

        val actualSize = ModelPartialFile.sizeOrZero(partial)
        if (actualSize <= 0L) throw IOException("Downloaded GGUF model is empty.")
        if (!ModelDownloadPolicy.isExpectedSize(expectedSize, actualSize)) throw IOException("Model size verification failed.")
        val actualSha = sha256(partial)
        if (!expectedSha.isNullOrBlank() && !actualSha.equals(expectedSha, ignoreCase = true)) {
            partial.delete()
            return failure("SHA-256 verification failed. The downloaded file was discarded.")
        }
        ModelFileFinalizer.replaceVerifiedPartial(partial, destination)
        ModelPartialFile.deleteStalePartials(destination)
        setProgress(workDataOf(KEY_PROGRESS to 100, KEY_DOWNLOADED to actualSize, KEY_SIZE to actualSize))
        return Result.success(
            workDataOf(KEY_RESULT_PATH to destination.absolutePath, KEY_RESULT_SHA256 to actualSha, KEY_RESULT_SIZE to actualSize)
        )
    }

    private fun sha256(file: File): String {
        val path = file.toPath()
        if (!Files.isRegularFile(path, LinkOption.NOFOLLOW_LINKS)) {
            throw IOException("Model hash input must be a regular non-symlink file.")
        }
        val digest = MessageDigest.getInstance("SHA-256")
        val options = setOf<OpenOption>(StandardOpenOption.READ, LinkOption.NOFOLLOW_LINKS)
        FileChannel.open(path, options).use { channel ->
            val buffer = ByteBuffer.allocate(256 * 1024)
            while (true) {
                buffer.clear()
                val count = channel.read(buffer)
                if (count < 0) break
                if (count == 0) continue
                buffer.flip()
                digest.update(buffer)
            }
        }
        return digest.digest().joinToString("") { "%02x".format(it) }
    }

    private fun createForegroundInfo(text: String): ForegroundInfo {
        val manager = applicationContext.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            manager.createNotificationChannel(
                NotificationChannel(CHANNEL_ID, "Model downloads", NotificationManager.IMPORTANCE_LOW)
            )
        }
        val notification = NotificationCompat.Builder(applicationContext, CHANNEL_ID)
            .setSmallIcon(R.drawable.ic_chatplus_mark)
            .setContentTitle("Chat+ model download")
            .setContentText(text)
            .setOngoing(true)
            .setOnlyAlertOnce(true)
            .setProgress(0, 0, true)
            .build()
        val serviceType = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC
        } else {
            0
        }
        return ForegroundInfo(NOTIFICATION_ID, notification, serviceType)
    }

    private fun failure(message: String): Result = Result.failure(workDataOf(KEY_ERROR to message.take(240)))

    companion object {
        const val KEY_PROGRESS = "progress"
        const val KEY_REVISION = "revision"
        const val KEY_DOWNLOADED = "downloaded_bytes"
        const val KEY_SIZE = "size_bytes"
        const val KEY_ERROR = "error"
        const val KEY_RESULT_PATH = "result_path"
        const val KEY_RESULT_SHA256 = "result_sha256"
        const val KEY_RESULT_SIZE = "result_size"

        private const val KEY_REPOSITORY = "repository"
        private const val KEY_PATH = "path"
        private const val KEY_SHA256 = "sha256"
        private const val CHANNEL_ID = "chatplus_model_downloads"
        private const val NOTIFICATION_ID = 7301
        private const val MAX_RETRIES = 5
        private const val PROGRESS_INTERVAL_BYTES = 2L * 1024L * 1024L

        fun uniqueWorkName(repository: String, path: String): String {
            val digest = MessageDigest.getInstance("SHA-256")
                .digest("$repository/$path".toByteArray())
                .take(12)
                .joinToString("") { "%02x".format(it) }
            return "chatplus-gguf-$digest"
        }

        fun enqueue(context: Context, repository: String, revision: String, file: GgufFile) {
            val revisionTag = ModelDownloadRequestPolicy.revisionTagOrNull(revision)
                ?: throw IllegalArgumentException("Model download requires a pinned commit SHA.")
            val request = OneTimeWorkRequestBuilder<ModelDownloadWorker>()
                .setInputData(
                    Data.Builder()
                        .putString(KEY_REPOSITORY, repository)
                        .putString(KEY_REVISION, revision)
                        .putString(KEY_PATH, file.path)
                        .putLong(KEY_SIZE, file.sizeBytes)
                        .putString(KEY_SHA256, file.sha256)
                        .build()
                )
                .addTag(revisionTag)
                .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
                .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 30, TimeUnit.SECONDS)
                .build()
            WorkManager.getInstance(context).enqueueUniqueWork(
                uniqueWorkName(repository, file.path),
                ExistingWorkPolicy.KEEP,
                request
            )
        }
    }
}


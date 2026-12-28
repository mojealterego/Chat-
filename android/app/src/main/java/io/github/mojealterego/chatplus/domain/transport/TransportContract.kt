package io.github.mojealterego.chatplus.domain.transport

/**
 * Transport-neutral contract for PAULA-compatible messages and optional Zenoh adapters.
 * Implementations must run on an IO dispatcher, never on Android's main thread.
 * Implementations must not persist credentials or log payload bytes.
 */
sealed interface TransportResult<out T> {
    data class Accepted<T>(val value: T) : TransportResult<T>
    data class Failed(val reason: TransportFailure) : TransportResult<Nothing>
}

enum class TransportFailure(val retryable: Boolean) {
    OFFLINE(true),
    TIMEOUT(true),
    BACKPRESSURE(true),
    TEMPORARY_UNAVAILABLE(true),
    AUTHENTICATION(false),
    REJECTED(false),
    INVALID_MESSAGE(false),
    EXPIRED(false),
    CLOSED(false),
    INTERNAL(true)
}

enum class TransportConnectionState {
    DISCONNECTED,
    CONNECTING,
    CONNECTED,
    DEGRADED,
    CLOSED
}

/**
 * Immutable bounded message. ByteArray is defensively copied on input and output.
 * Topic names are exact key expressions; wildcard expressions are intentionally rejected.
 */
class TransportMessage(
    val messageId: String,
    val tenantId: String,
    val topic: String,
    payload: ByteArray,
    val issuedAtEpochMs: Long,
    val expiresAtEpochMs: Long
) {
    private val payloadBytes: ByteArray = payload.copyOf()

    val payload: ByteArray
        get() = payloadBytes.copyOf()

    val payloadSizeBytes: Int
        get() = payloadBytes.size

    init {
        require(MESSAGE_ID.matches(messageId)) {
            "Message ID must be 32 lowercase hexadecimal characters."
        }
        require(TENANT_ID.matches(tenantId)) { "Tenant ID is invalid." }
        require(isValidTopic(topic)) { "Topic must be a bounded exact path without wildcards." }
        require(payloadBytes.isNotEmpty() && payloadBytes.size <= MAX_PAYLOAD_BYTES) {
            "Payload must contain 1..$MAX_PAYLOAD_BYTES bytes."
        }
        require(issuedAtEpochMs >= 0L && expiresAtEpochMs > issuedAtEpochMs) {
            "Message timestamps are invalid."
        }
        require(expiresAtEpochMs - issuedAtEpochMs <= MAX_TTL_MS) {
            "Message TTL exceeds $MAX_TTL_MS milliseconds."
        }
    }

    fun validityAt(nowEpochMs: Long): TransportFailure? = when {
        nowEpochMs < 0L -> TransportFailure.INVALID_MESSAGE
        nowEpochMs < issuedAtEpochMs -> TransportFailure.INVALID_MESSAGE
        nowEpochMs > expiresAtEpochMs -> TransportFailure.EXPIRED
        else -> null
    }

    override fun equals(other: Any?): Boolean =
        other is TransportMessage &&
            messageId == other.messageId &&
            tenantId == other.tenantId &&
            topic == other.topic &&
            payloadBytes.contentEquals(other.payloadBytes) &&
            issuedAtEpochMs == other.issuedAtEpochMs &&
            expiresAtEpochMs == other.expiresAtEpochMs

    override fun hashCode(): Int {
        var result = messageId.hashCode()
        result = 31 * result + tenantId.hashCode()
        result = 31 * result + topic.hashCode()
        result = 31 * result + payloadBytes.contentHashCode()
        result = 31 * result + issuedAtEpochMs.hashCode()
        result = 31 * result + expiresAtEpochMs.hashCode()
        return result
    }

    companion object {
        const val MAX_PAYLOAD_BYTES: Int = 65_536
        const val MAX_TTL_MS: Long = 60_000L
        private val MESSAGE_ID = Regex("[0-9a-f]{32}")
        private val TENANT_ID = Regex("[a-z][a-z0-9_-]{0,63}")
        private val TOPIC_SEGMENT = Regex("[a-z0-9][a-z0-9_-]{0,63}")

        fun isValidTopic(value: String): Boolean {
            if (value.isBlank() || value.length > 256 || value.startsWith('/') || value.endsWith('/')) {
                return false
            }
            return value.split('/').all { segment ->
                segment != "." && segment != ".." && TOPIC_SEGMENT.matches(segment)
            }
        }
    }
}

data class DeliveryReceipt(
    val messageId: String,
    val acceptedAtEpochMs: Long,
    val duplicate: Boolean
) {
    init {
        require(Regex("[0-9a-f]{32}").matches(messageId)) { "Receipt message ID is invalid." }
        require(acceptedAtEpochMs >= 0L) { "Receipt timestamp is invalid." }
    }
}

/**
 * Port only. The future Zenoh adapter must validate PAULA HMAC envelopes, apply
 * per-tenant ACLs, bound queues, and map remote acknowledgements to DeliveryReceipt.
 * close() returns a result because native session shutdown can fail or time out.
 */
interface MessageTransport {
    fun connect(): TransportResult<Unit>

    fun connectionState(): TransportConnectionState

    fun publish(
        message: TransportMessage,
        nowEpochMs: Long
    ): TransportResult<DeliveryReceipt>

    fun close(): TransportResult<Unit>
}

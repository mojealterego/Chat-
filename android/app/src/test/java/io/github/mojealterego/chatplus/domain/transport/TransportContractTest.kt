package io.github.mojealterego.chatplus.domain.transport

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Assert.fail
import org.junit.Test

class TransportContractTest {
    private fun validMessage(
        payload: ByteArray = byteArrayOf(1, 2, 3),
        issuedAt: Long = 1_000L,
        expiresAt: Long = issuedAt + 60_000L
    ) = TransportMessage(
        messageId = "0123456789abcdef0123456789abcdef",
        tenantId = "tenant_1",
        topic = "chat/messages/send",
        payload = payload,
        issuedAtEpochMs = issuedAt,
        expiresAtEpochMs = expiresAt
    )

    @Test
    fun payloadIsDefensivelyCopied() {
        val input = byteArrayOf(1, 2, 3)
        val message = validMessage(payload = input)
        input[0] = 9
        val returned = message.payload
        returned[1] = 9
        assertArrayEquals(byteArrayOf(1, 2, 3), message.payload)
    }

    @Test
    fun enforcesPayloadLimitAndNonEmptyPayload() {
        validMessage(payload = ByteArray(TransportMessage.MAX_PAYLOAD_BYTES))
        assertRejected { validMessage(payload = byteArrayOf()) }
        assertRejected { validMessage(payload = ByteArray(TransportMessage.MAX_PAYLOAD_BYTES + 1)) }
    }

    @Test
    fun rejectsInvalidIdentityAndTopics() {
        val base = validMessage()
        assertRejected { TransportMessage("UPPERCASE", base.tenantId, base.topic, base.payload, 1, 2) }
        assertRejected { TransportMessage(base.messageId, "Tenant", base.topic, base.payload, 1, 2) }
        for (topic in listOf("/chat", "chat/", "chat//send", "chat/../send", "chat/*", "chat/**", "chat/send?x")) {
            assertRejected { TransportMessage(base.messageId, base.tenantId, topic, base.payload, 1, 2) }
        }
    }

    @Test
    fun enforcesTtlAndTimestampBoundaries() {
        assertRejected { validMessage(issuedAt = -1L, expiresAt = 1L) }
        assertRejected { validMessage(issuedAt = 10L, expiresAt = 10L) }
        assertRejected {
            validMessage(issuedAt = 10L, expiresAt = 10L + TransportMessage.MAX_TTL_MS + 1L)
        }
        val message = validMessage(issuedAt = 1_000L, expiresAt = 2_000L)
        assertEquals(null, message.validityAt(1_000L))
        assertEquals(null, message.validityAt(2_000L))
        assertEquals(TransportFailure.INVALID_MESSAGE, message.validityAt(999L))
        assertEquals(TransportFailure.EXPIRED, message.validityAt(2_001L))
    }

    @Test
    fun receiptValidatesMessageIdentityAndTimestamp() {
        DeliveryReceipt("0123456789abcdef0123456789abcdef", 2_000L, duplicate = false)
        assertRejected { DeliveryReceipt("bad-id", 2_000L, duplicate = false) }
        assertRejected { DeliveryReceipt("0123456789abcdef0123456789abcdef", -1L, duplicate = false) }
    }

    @Test
    fun failureRetryabilityIsExplicit() {
        assertTrue(TransportFailure.OFFLINE.retryable)
        assertTrue(TransportFailure.BACKPRESSURE.retryable)
        assertFalse(TransportFailure.AUTHENTICATION.retryable)
        assertFalse(TransportFailure.EXPIRED.retryable)
        assertFalse(TransportFailure.CLOSED.retryable)
    }

    @Test
    fun acceptedAndFailureResultTypesAreDisjoint() {
        val receipt = DeliveryReceipt("0123456789abcdef0123456789abcdef", 1_100L, false)
        val accepted: TransportResult<DeliveryReceipt> = TransportResult.Accepted(receipt)
        val failed: TransportResult<DeliveryReceipt> = TransportResult.Failed(TransportFailure.OFFLINE)
        assertTrue(accepted is TransportResult.Accepted)
        assertTrue(failed is TransportResult.Failed)
    }

    @Test
    fun simulatedTransportCoversOfflineBackpressureAndIdempotency() {
        val fake = FakeMessageTransport()
        val message = validMessage()
        assertEquals(TransportResult.Failed(TransportFailure.OFFLINE), fake.publish(message, 1_100L))
        assertEquals(TransportResult.Accepted(Unit), fake.connect())
        fake.failNext(TransportFailure.BACKPRESSURE)
        assertEquals(TransportResult.Failed(TransportFailure.BACKPRESSURE), fake.publish(message, 1_100L))
        val first = fake.publish(message, 1_100L) as TransportResult.Accepted
        assertFalse(first.value.duplicate)
        val replay = fake.publish(message, 1_101L) as TransportResult.Accepted
        assertTrue(replay.value.duplicate)
        val conflict = TransportMessage(
            message.messageId, message.tenantId, message.topic, byteArrayOf(8, 8),
            message.issuedAtEpochMs, message.expiresAtEpochMs
        )
        assertEquals(TransportResult.Failed(TransportFailure.REJECTED), fake.publish(conflict, 1_102L))
        fake.failNext(TransportFailure.TIMEOUT)
        assertEquals(TransportResult.Failed(TransportFailure.TIMEOUT), fake.close())
        assertEquals(TransportConnectionState.DEGRADED, fake.connectionState())
        assertEquals(TransportResult.Accepted(Unit), fake.close())
        assertEquals(TransportResult.Failed(TransportFailure.CLOSED), fake.publish(message, 1_103L))
    }

    private class FakeMessageTransport : MessageTransport {
        private var state = TransportConnectionState.DISCONNECTED
        private var nextFailure: TransportFailure? = null
        private val accepted = mutableMapOf<Pair<String, String>, Pair<TransportMessage, DeliveryReceipt>>()

        fun failNext(reason: TransportFailure) {
            nextFailure = reason
        }

        override fun connect(): TransportResult<Unit> {
            if (state == TransportConnectionState.CLOSED) return TransportResult.Failed(TransportFailure.CLOSED)
            state = TransportConnectionState.CONNECTED
            return TransportResult.Accepted(Unit)
        }

        override fun connectionState(): TransportConnectionState = state

        override fun publish(message: TransportMessage, nowEpochMs: Long): TransportResult<DeliveryReceipt> {
            if (state == TransportConnectionState.CLOSED) return TransportResult.Failed(TransportFailure.CLOSED)
            if (state != TransportConnectionState.CONNECTED) return TransportResult.Failed(TransportFailure.OFFLINE)
            message.validityAt(nowEpochMs)?.let { return TransportResult.Failed(it) }
            nextFailure?.let {
                nextFailure = null
                return TransportResult.Failed(it)
            }
            val key = message.tenantId to message.messageId
            val previous = accepted[key]
            if (previous != null) {
                return if (previous.first == message) {
                    TransportResult.Accepted(previous.second.copy(duplicate = true))
                } else {
                    TransportResult.Failed(TransportFailure.REJECTED)
                }
            }
            val receipt = DeliveryReceipt(message.messageId, nowEpochMs, duplicate = false)
            accepted[key] = message to receipt
            return TransportResult.Accepted(receipt)
        }

        override fun close(): TransportResult<Unit> {
            if (state == TransportConnectionState.CLOSED) return TransportResult.Accepted(Unit)
            nextFailure?.let {
                nextFailure = null
                state = TransportConnectionState.DEGRADED
                return TransportResult.Failed(it)
            }
            state = TransportConnectionState.CLOSED
            return TransportResult.Accepted(Unit)
        }
    }

    private fun assertRejected(block: () -> Unit) {
        try {
            block()
            fail("Expected validation rejection")
        } catch (_: IllegalArgumentException) {
            // Expected domain validation failure.
        }
    }
}

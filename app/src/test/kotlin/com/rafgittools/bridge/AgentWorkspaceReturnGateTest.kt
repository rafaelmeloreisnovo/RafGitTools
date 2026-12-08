package com.rafgittools.bridge

import java.io.ByteArrayInputStream
import org.junit.Assert.*
import org.junit.Test

class AgentWorkspaceReturnGateTest {
    private val id = "12345678-1234-4234-8234-123456789abc"
    private val hash = "a".repeat(64)
    private val wire = AgentWorkspaceReturnGate.expected(id, hash)
    private fun accepts(s: String) = AgentWorkspaceReturnGate.matches(
        ByteArrayInputStream(s.toByteArray(Charsets.UTF_8)), id, hash)

    @Test fun canonicalAndCliNewline() {
        assertTrue(accepts(wire))
        assertTrue(accepts(wire + "\n"))
    }

    @Test fun wrongIdentityAndDigest() {
        assertFalse(accepts(wire.replace(id, "12345678-1234-4234-8234-123456789abd")))
        assertFalse(accepts(wire.replace(hash, "b".repeat(64))))
    }

    @Test fun rejectsPromotionAndDuplicates() {
        assertFalse(accepts(wire.replace("PENDING_HUMAN", "APPROVED")))
        assertFalse(accepts(wire.replace("NOT_EXECUTED", "EXECUTED")))
        assertFalse(accepts(wire.replace("false", "true")))
        assertFalse(accepts(wire.dropLast(1) + ",\"claim_allowed\":false}"))
    }

    @Test fun rejectsTruncationAndTrailingBytes() {
        assertFalse(accepts(wire.dropLast(1)))
        assertFalse(accepts(wire + "\n\n"))
        assertFalse(accepts(wire + "x".repeat(5000)))
    }

    @Test fun invalidBinding() {
        assertThrows(IllegalArgumentException::class.java) {
            AgentWorkspaceReturnGate.expected("invalid", hash)
        }
    }
}

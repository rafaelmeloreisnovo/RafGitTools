package com.rafgittools.bridge

import java.io.InputStream

/** Accept only the existing Python producer's canonical, non-authoritative admission receipt. */
object AgentWorkspaceReturnGate {
    const val MAX_BYTES = 4096
    private val uuid = Regex("[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}")
    private val digest = Regex("[0-9a-f]{64}")

    fun expected(interactionId: String, intentSha256: String): String {
        require(uuid.matches(interactionId) && digest.matches(intentSha256))
        return """{"approval":"PENDING_HUMAN","authority":"TOKEN_VAZIO","claim_allowed":false,"execution":"NOT_EXECUTED","intent_sha256":"$intentSha256","interaction_id":"$interactionId","schema":"rafaelia.agent-admission-receipt.v1","validation":"PASS_PROPOSAL_SHAPE_ONLY"}"""
    }

    /** Exact canonical bytes, optionally one final LF from the CLI. No identity or execution proof. */
    fun matches(input: InputStream, interactionId: String, intentSha256: String): Boolean {
        val expected = expected(interactionId, intentSha256).toByteArray(Charsets.UTF_8)
        check(expected.size + 1 <= MAX_BYTES)
        for (byte in expected) {
            if (input.read() != (byte.toInt() and 0xff)) return false
        }
        return when (input.read()) {
            -1 -> true
            10 -> input.read() == -1
            else -> false
        }
    }
}

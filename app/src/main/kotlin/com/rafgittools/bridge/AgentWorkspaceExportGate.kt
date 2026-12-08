package com.rafgittools.bridge

import java.io.InputStream
import java.io.OutputStream

/** Bounded SAF byte custody only. Never grants execution or remote authority. */
object AgentWorkspaceExportGate {
    const val MAX_BYTES = 16384

    fun payload(snapshot: String): ByteArray {
        val bytes = snapshot.toByteArray(Charsets.UTF_8)
        require(bytes.isNotEmpty() && bytes.size <= MAX_BYTES) { "EXPORT_SIZE" }
        return bytes
    }

    fun writeAndVerify(snapshot: String, output: () -> OutputStream?, input: () -> InputStream?) {
        val expected = payload(snapshot)
        output()?.use { stream ->
            stream.write(expected)
            stream.flush()
        } ?: error("EXPORT_WRITE_UNAVAILABLE")
        input()?.use { stream ->
            for (byte in expected) {
                check(stream.read() == (byte.toInt() and 0xff)) { "EXPORT_READBACK_MISMATCH" }
            }
            check(stream.read() == -1) { "EXPORT_READBACK_TRAILING" }
        } ?: error("EXPORT_READBACK_UNAVAILABLE")
    }
}

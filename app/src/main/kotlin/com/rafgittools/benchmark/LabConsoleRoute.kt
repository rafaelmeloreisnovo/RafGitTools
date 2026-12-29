package com.rafgittools.benchmark

/** Only the explicit loopback console URL is accepted, never an arbitrary web target. */
object LabConsoleRoute {
    private val pattern = Regex("http://127\\.0\\.0\\.1:([1-9][0-9]{0,4})/#([A-Za-z0-9_-]{43})")
    fun accepted(raw: String): String? {
        val value = raw.trim()
        val match = pattern.matchEntire(value) ?: return null
        return value.takeIf { match.groupValues[1].toInt() in 1024..65535 }
    }
}

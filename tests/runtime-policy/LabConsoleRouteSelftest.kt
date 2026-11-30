package com.rafgittools.benchmark

fun main() {
    val token = "A".repeat(43)
    val good = "http://127.0.0.1:8765/#$token"
    check(LabConsoleRoute.accepted(good) == good)
    check(LabConsoleRoute.accepted(" $good ") == good)
    for (bad in listOf("https://127.0.0.1:8765/#$token", "http://localhost:8765/#$token",
        "http://127.0.0.1:99999/#$token", "http://127.0.0.1:80/#$token",
        "http://127.0.0.1:8765/evil#$token", "http://127.0.0.1:8765/?a=b#$token",
        "http://127.0.0.1:8765/#short", "http://127.0.0.1:8765@evil.example/#$token",
        "intent://127.0.0.1:8765/#$token", "$good?extra")) {
        check(LabConsoleRoute.accepted(bad) == null)
    }
    println("PASS_SCOPED: 12 JVM route checks")
}

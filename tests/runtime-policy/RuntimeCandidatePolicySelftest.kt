package com.rafgittools.benchmark

fun main() {
    val a = "a".repeat(64)
    val b = "b".repeat(64)
    val c = "c".repeat(64)
    val t = RuntimeCandidatePolicy.Target("q16-v1", a, b, "arm64-fixture", 1024)
    val java = RuntimeCandidatePolicy.Trial(RuntimeCandidatePolicy.Backend.ART_DEX,
        t.workloadId, a, b, c, t.environmentId, 31, 100, 256, true, true)
    val elf = java.copy(backend = RuntimeCandidatePolicy.Backend.ELF_NEON, endToEndP95Ns = 120)
    val gpu = java.copy(backend = RuntimeCandidatePolicy.Backend.GPU, endToEndP95Ns = 40)
    fun pick(vararg trials: RuntimeCandidatePolicy.Trial) = RuntimeCandidatePolicy.recommend(t, trials.toList())
    check(pick(java, elf) == java)
    check(pick(java, gpu) == gpu)
    check(pick(java, gpu.copy(availableInCaller = false)) == java)
    check(pick(java, gpu.copy(verified = false)) == java)
    check(pick(java, gpu.copy(outputSha256 = a)) == java)
    check(pick(java, gpu.copy(inputSha256 = b)) == java)
    check(pick(java, gpu.copy(environmentId = "other")) == java)
    check(pick(java, gpu.copy(peakBytes = 1025)) == java)
    check(pick(java, gpu.copy(peakBytes = 0)) == java)
    check(pick(java, gpu.copy(samples = 4)) == java)
    check(pick(java, gpu.copy(endToEndP95Ns = 0)) == java)
    check(pick(java, gpu.copy(artifactSha256 = "unknown")) == java)
    check(pick() == null)
    check(pick(java, java.copy(backend = RuntimeCandidatePolicy.Backend.ELF_SCALAR, peakBytes = 128))?.peakBytes == 128L)
    println("PASS_SCOPED 14/14 synthetic policy checks; no device/backend execution")
}

package com.rafgittools.benchmark

/** Control plane only. No executor, automatic dispatch or runtime claim. */
object RuntimeCandidatePolicy {
    enum class Backend { ART_DEX, ELF_SCALAR, ELF_NEON, GPU, QEMU_TCG, KVM, GZVM }
    data class Trial(
        val backend: Backend,
        val workloadId: String,
        val inputSha256: String,
        val outputSha256: String,
        val artifactSha256: String,
        val environmentId: String,
        val samples: Int,
        val endToEndP95Ns: Long,
        val peakBytes: Long,
        val availableInCaller: Boolean,
        val verified: Boolean
    )
    data class Target(
        val workloadId: String,
        val inputSha256: String,
        val expectedOutputSha256: String,
        val environmentId: String,
        val maxPeakBytes: Long,
        val minSamples: Int = 5
    )
    private val sha256 = Regex("[0-9a-f]{64}")

    /** P95 includes launch/JNI/IPC, transfer, compute and synchronization.
     * Only exact-output workloads; approximate arithmetic needs its own contract.
     * This recommendation is not execution authority or physical verification.
     */
    fun recommend(target: Target, trials: List<Trial>): Trial? {
        require(target.workloadId.isNotBlank() && target.environmentId.isNotBlank())
        require(sha256.matches(target.inputSha256) && sha256.matches(target.expectedOutputSha256))
        require(target.maxPeakBytes > 0 && target.minSamples >= 5)
        return trials.asSequence().filter {
            it.availableInCaller && it.verified &&
                it.workloadId == target.workloadId && it.environmentId == target.environmentId &&
                it.inputSha256 == target.inputSha256 && it.outputSha256 == target.expectedOutputSha256 &&
                sha256.matches(it.artifactSha256) && it.samples >= target.minSamples &&
                it.endToEndP95Ns > 0 && it.peakBytes in 1..target.maxPeakBytes
        }.minWithOrNull(compareBy<Trial> { it.endToEndP95Ns }
            .thenBy { it.peakBytes }.thenBy { it.backend.ordinal }.thenBy { it.artifactSha256 })
    }
}

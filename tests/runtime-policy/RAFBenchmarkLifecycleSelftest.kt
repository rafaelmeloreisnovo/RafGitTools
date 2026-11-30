// SPDX-License-Identifier: GPL-3.0-or-later
// RAFCODEPHI — host adversarial test for worker lifecycle, not Android performance.
package com.rafgittools.benchmark
fun main() {
    for (workload in RafBenchmarkCore.allowedWorkloads) {
        val reference = RafBenchmarkCore.run(1, 256, workload)
        for (workers in listOf(2,4,8)) {
            val candidate = RafBenchmarkCore.run(workers, 256, workload)
            check(candidate.outputSha256 == reference.outputSha256)
            check(candidate.checksum == reference.checksum)
            check(candidate.measurementProtocol == RafBenchmarkCore.RAF_MEASUREMENT_PROTOCOL)
        }
    }
    Thread.currentThread().interrupt()
    var failed = false
    try { RafBenchmarkCore.run(4, 256) } catch (_: InterruptedException) { failed = true }
    check(failed)
    Thread.interrupted()
    check(RafBenchmarkCore.run(2,256).elapsedNs > 0)
    println("PASS_SCOPED 9 differential worker pairs and interrupted-run recovery")
}

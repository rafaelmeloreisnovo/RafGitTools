# RAFYML root reachability hotfix — S1

Parent main: f82e124f359335aec81bec833cfdbdd54675c3a4; predecessor: receipts/2026-11-09_RAFYML_L0_GRAPH_SCOPED_V1.md.
Scope: source + existing test + existing gate, no public API, grammar, workflow, or dependency change. Caller scratch remains one byte/node. Worst-case scan O(n²), bounded n <= 4096; performance not measured.

Local reconstructed original blobs matched Git provider: ee7e9bbfbaaec44d4798a3e12c19d3206736001b, 30c682f149228c0fa31e1a663d540fbab1352d83, 72119c96bb9e11566dd35d279df91c7012cba2c6. Baseline with 19 checks: 2 failures (detached two-node and self cycles accepted). Candidate 19/19 GCC and Clang O0/O2/Os, ASan/UBSan 19/19. Existing multi-ABI gate updated from 16 to 19 vectors and executed locally: two deterministic ARM objects per target, ELF class/machine/endian verified, empty undefined symbols; ARMv7 SHA256 0f006bf82b70050e90e562020e9d6f0d50cd5ff40f7b811267cf7cd137dfdcf3; ARM64 SHA256 ccebcb109e54151738c546586a2c5d0d6a35356ade146e7f90b0ed4b39526fb5. Additional i386/x86_64 freestanding object compilation and empty nm -u. Candidate Git blob IDs locally observed: 4691bda8b060ee6b3cb52612ff5d88aee8e27502, 7ea4f642c5a7e302c1e9d534ad38ae711abe74f3, 8224be31076de5b6d54e09bf08415d254aa0606f. CI and physical runtime NOT_RUN at receipt creation; claim_allowed=false.

Rollback: retain parent; do not promote candidate, or revert candidate commit on authorized target. No auto-merge, release or claim promotion.

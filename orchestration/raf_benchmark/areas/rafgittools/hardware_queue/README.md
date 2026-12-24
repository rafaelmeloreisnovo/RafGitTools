# Hardware benchmark queue V1 — candidate / HOLD

Additive Termux/host adapter to the existing Raf Benchmark area. Does not change Android launcher, manual SAF consent, licenses, CI, or release policy. RafGitTools owns this adapter; producer-specific kernels must be integrated separately and pinned. Public repository: **synthetic parameters only**, never private files, device receipts, credentials, or private links. No arbitrary command, download, shell execution, or remote executable. GitHub authentication is transport, not device permission; the local operator explicitly authorizes one pinned job. No schedule, daemon, auto-merge or publication.

## Run
Trusted locally reviewed checkout of this module, Python 3 with ctypes, clang or cc, GitHub CLI authenticated on github.com. Dependencies are hosted boundary (not freestanding); kernel arithmetic has no clock/heap/platform API, shared object is hosted. Authenticate with gh auth login if needed. Use:
```
python3 orchestration/raf_benchmark/areas/rafgittools/hardware_queue/run.py --job OMEGA92-TRIAD20 --ref <40-hex-request-commit> --authorize-local
```
Replace ref with exact request commit. Use the trusted runner checkout; do not execute downloaded job content or automatically update runner source. One job per invocation; same job+payload cannot overwrite receipt. On crash stale lock requires inspection before operator clears it; no automatic cleanup of interrupted locks. Network and compilation calls have 30s timeouts; native workload is bounded by fixed rounds/samples (not a watchdog). Run on own device, adequate battery/memory and thermal state. No physical hardware result is claimed here.

## Registry
- relmat256: sparse/dense synthetic pair traversal with 256 positions, rounds 1..256.
- triad20: 3840 positions (20 × 192), rounds 1..4. Not integrated Fiber/Trinity/BitOmega or simultaneous physical cores.
- CRC32C and Q16 known-answer checks run before measurements; not throughput benchmarks.
- Unknown workload rejects, add a reviewed local adapter first. No arbitrary executable paths or parameters.
- Median of up to 7 samples, monotonic observer outside C compute; includes ctypes overhead, fixed dense/sparse order (thermal/order bias possible). Checksum equality is not full pair-state equivalence. No overclock, cache hierarchy or hardware scaling claim.
- Private receipt under ~/.local/state/rafbenchmark; hash binds exact request, native source, shared object, controller, output checksum, timings, architecture and compiler. Not hardware attestation. No upload; private result return via user-selected authorized destination is separate. Supabase narrow device auth/receipt channel remains BLOCKED until identity/ACL validated. No credentials embedded.
- Run tests with python3 selftest.py. Host reference validation only. Android native build and execution NOT_RUN. Rollback: leave branch unmerged; preserve original receipts. claim_allowed=false.


## Authenticated batch session
After locally reviewing the runner checkout, use `python3 orchestration/raf_benchmark/areas/rafgittools/hardware_queue/session.py --authorize-session`. Reads only JSON from dedicated `benchmark/inbox-v1` at one resolved immutable commit, validates all entries before work, up to 20 jobs, one local authorization for the batch. Skips verified prior receipts; fails closed on malformed jobs or failures. No auto-updating code, no background schedule; new requests are visible on the next session. 120 s subprocess deadline per job; interrupted lock is intentionally retained for inspection. Do not publish hardware receipts. The inbox is public, synthetic-only; private Supabase result channel not provisioned. Cross-compiled freestanding objects are not an APK or a device run.


## Local integration test
`python3 integration_test.py` uses a fake GitHub CLI only for transport; actual C compilation, computation, sampling and receipt readback run locally. Verifies two jobs, repeat skip, malformed entries and corrupt receipt rejection. Not evidence of real GitHub authentication or Android execution. V1 supports at most 20 queued JSON entries in this inbox; a successor partition protocol is needed before growing beyond this cap. No existing APK consent change. Failed jobs terminate the batch and do not receive success receipts.


## Supabase private channel (candidate)
Use `python3 supabase_session.py --identity-only` after creating your own confirmed project Auth user. Supply project ref and publishable key locally, not service_role or an administrative token. Password and JWT never stored by this adapter. Send only the AUTH_UID to the authorized operator for job assignment. Jobs with NULL owner are inaccessible. Once assigned, `python3 supabase_session.py --authorize-session` fetches bounded synthetic requests and writes exact UTF-8 receipt text + SHA-256 to owner-scoped tables `raf_bench_jobs_v1` and `raf_bench_receipts_v1`; receipts have no client UPDATE/DELETE. No direct Google Drive upload; authorized operator can archive receipts there. No proof of device identity, no arbitrary code, no schedule. Local session auth and explicit consent required. Network interruptions after local run can be retried without replacing receipt. Actual hosted Auth login and Android end-to-end NOT_RUN. Existing GitHub path preserved.

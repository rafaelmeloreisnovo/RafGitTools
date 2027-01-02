# RafGitTools — true roadmap / code and interoperability audit S4

**Candidate / HOLD — 2027-01-02.** Source main@1328f6edf86f59699251a412c40dbc5e567ebb77, tree aaae69232974388fddc5f9a2e53b35da5ae6b2a1. Historical levels, evidence, and 288 requirements preserved. Git provider tree returned 3,000 entries, truncated=false; 142 retrieved text files independently hash-bound. Full semantic audit was not performed.

- Predecessor: [PR #877 S3 receipt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/56ca838b58ddb0cfbfcb8b51851405c8f7747ca6/receipts/MU-RAFGITTOOLS-ROADMAP-S3.json). START 53230504342 fails workflow topology allowlist and final receipt; conflicting draft preserved. No reuse of its workflow modifications.
- Authority: RafGitTools AGENTS.md; Mapa contract blob 20b2a9fb3ef251726fcaffca5a73059f6bc91f4a (routing not Android proof).
- [S4 receipt](../../receipts/MU-RAFGITTOOLS-ROADMAP-S4.json); rollback by withholding merge or successor revert. claim_allowed=false; release_allowed=false; ALL_DONE=false.

## Exact-head provider evidence

[START 53230668354](https://github.com/rafaelmeloreisnovo/RafGitTools/actions/runs/53230668354) completed success on observed SHA, 23 jobs: 10 success, 13 skipped. Android job 164842920296: assembleDevDebug, APK verification/SHA task, upload, testDevDebugUnitTest, **assembleDevDebugAndroidTest (compilation only)** and lintDevDebug succeeded. No connected instrumentation/device execution asserted. CodeQL Actions + Java/Kotlin, topology, Python, federation, docs claim boundary, coherence and final receipt succeeded. No individual Android XML (including HomeAuthHydrationTest) read. Coherence includes RAFANDROID/Silicon Light ARM object/host gates, BrowserRaf C wire fixture and benchmark lifecycle, not physical execution.

DevDebug artifact archive ID 18438611887, provider archive digest sha256:e132d2df62a75f26688f8e81df3e681f865f3a25b9bd8283c789e2a9411ffbd5, 32,566,105 bytes (archive, NOT APK bytes/size). Final receipt artifact 18438725824; Android diagnostics 18438517738. Archive bytes and APK byte hash not downloaded. 2026-08-14 checkpoint preserved.

[Dependabot 53230852400](https://github.com/rafaelmeloreisnovo/RafGitTools/actions/runs/53230852400) failed at Run Dependabot on same SHA; dependency submission 53230666798 succeeded separately. Cause/advisory applicability not recovered. Provider enforcement and signed release skipped; branch readback protected=false; protection API 403, rulesets collection empty; effective mandatory checks/review enforcement not established. No signing/release/ACL changes.

## Integration: producer → consumer → falsifier

| Gate | Observation | Next gate / owner |
|---|---|---|
| RGT-S4-01 HOME→Drive/SAF | REPRODUCED_SOURCE_CONTRADICTION. HOME 181–205 global Loading/Error hides tabs; 289–325 LOCAL has no independent tab and aliases Drive. DriveBridgeContent/SAF exists 358+,533. Static tests 3/3 assert the alias, not correct independent SAF. [#876](https://github.com/rafaelmeloreisnovo/RafGitTools/pull/876) restore candidate: START 53062292874 fails Post-APK Android verification/final receipt; scoped APK 53062292873 succeeds. | P0 app owner: fix #876 exact failure, then REMOTE/DRIVE/LOCAL × unauth/loading/error/restart physical acceptance. No competing UI change here. |
| RGT-S4-02 SAF→RafGitFS | PARTIAL. DRIVE verifies bytes/readback SHA-256, explicit recipient TOKEN_VAZIO. Deletes old same-name receipt before rename; interrupted rename can lose prior receipt (static failure window, not device-tested). FS/WRITE plan, approval, execution and rollback present; staging→workspace handoff not proved. | P0 custody: same-name collision, rename failure, crash; durable immutable receipt publication, explicit repo/ref/path then disposable provider readback. |
| RGT-S4-03 queue→worker→provider | RISK_STATIC. SYNC persists removal before item.execute(); termination/throw before requeue can lose operation. QUEUE per-instance lock, WORKER new snapshot, fixed temp path in AtomicFileQueueStorage; concurrent writers/replay unproved. RoomOfflineQueueStorage load mapNotNull silently drops decode failures. | P0 offline owner: kill after dequeue/before execute, after side-effect/before ack, corrupt row, two writers/duplicate IDs; durable in-flight/ack and idempotent replay. No untested Android patch. |
| RGT-S4-04 auth→Git/GitHub/providers | SOURCE_SCOPED: refresh/guard/owner filter, JGit lease, MultiPlatform adapter; SSH transport ≠ agent; PAT probe not all permissions. Org selector static 6/6. | P1 auth/data: expired/revoked token, 401/403, account scope, SSH changed host, disposable provider fixtures. |
| RGT-S4-05 RafGitFS plan→write | SOURCE_SCOPED. FS/WRITE, GOV/GOVR plan/approval/pre-image/receipt. Real provider authority and rollback fixture unverified. | P0 authority: no real write until exact pre-image/lease/rollback and protection rejection test. |
| RGT-S4-06 benchmark→runtime policy | SOURCE_SCOPED + CI host lifecycle. BENCH/BENCHUI/POLICY 1/2/4/8 workers, bounded buffers, workloads/select policy. No physical hardware metric or 400 GB throughput. | Device exact APK, ABI/kernel/RAM/storage, thermal, p50/p95, cancellation/OOM/storage bounds. |
| RGT-S4-07 BrowserRaf→cloud | BOUNDED. Host C wire fixture PASS; HTTP/ClientHello serialization, BROWSER HTTPS explicit fail-closed. Not authenticated browser/TLS. | P1 no credentials/corpus via plaintext; verified TLS/auth interoperability separately. |
| RGT-S4-08 mobile→Termux→Drive→RafPolimata/Vectra | CONTRACT_ONLY for new middleware: #873 adds config/docs; #872 adds schema/docs, no executor adapter in either diff. Existing queue/Drive/FS independent source. | P0 job creator→Termux→metrics→ZIPRAF→Drive readback→Vectra, each producer/consumer receipt, negative corrupt hash/wrong recipient/retry/storage gate. |
| RGT-S4-09 branch feedback→provenance | REPRODUCED_FALSE_ATTRIBUTION. Prior build bound arbitrary run to expected ref/hardcoded push even stale PR. Local fix preserves actual head/event and fences mismatched run/job identity. | P0 existing Middlefield scoped workflow; baseline 20/20, candidate 28/28; exact candidate CI pending. |
| RGT-S4-10 delivery map→current state | REPRODUCED_FALSE_PASS. Prior validator accepted invalid SHA/fabricated PASS. Local fix restricts historical V1 planning states, validates nonzero SHA/date shape; separate exact-head receipts. Does not establish SHA existence. | P0 existing START validator + unittest; 2/2 incl 7 negative subcases. Historical JSON untouched. |
| RGT-S4-11 terminal/GPG/LFS/LLM→device | BOUNDED/EXTERNAL_RUNTIME_GATED: terminal no PTY; LFS/GPG/worktree/bisect need external fixtures; LLM model/device and BrowserRaf network open. | P2 ABI/binary/model hashes and real runtime; no privilege elevation. |
| RGT-S4-12 release→device→distribution | BLOCKED_BY_EVIDENCE. Signing config and devDebug ≠ signed release/device/Play. | P0 before distribution: exact CI, review/rollback, signed digest, same artifact smoke and explicit release decision. |

Standards listed in the old roadmap (NIST, ISO/IEC, IEEE, IETF RFC, accessibility) remain requirements/references, not certification. No licenses, ACL, provider rules, workflow topology, private payload or device changed.

## Roadmap reconciliation

Historical row labels parsed: L4=9, L3=24, L2=21, L1=234, L0=0 (288). They contradict dated aggregate 130/34/124 and KPI 19. Neither is a current completion count. All historical labels preserved, including P33 historical 33/33 source report. No automatic L4 promotion. Current bounded source classifications:

- **4** DOCUMENTED_NOT_EXECUTION
- **65** HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED
- **7** NOT_DELIVERED_AS_SPECIFIED
- **12** RELEASE_EVIDENCE_OPEN
- **97** SOURCE_IMPLEMENTED_SCOPE
- **86** SOURCE_PARTIAL_OR_ADAPTER
- **17** TARGET_NOT_MEASURED

Source state ≠ execution ≠ APK build ≠ device ≠ release. SOURCE_IMPLEMENTED_SCOPE is a bounded identified code surface, not full feature acceptance. SOURCE_PARTIAL_OR_ADAPTER denotes incomplete end-to-end proof. NOT_DELIVERED_AS_SPECIFIED is limited to the inspected active path. HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED preserves original planning/evidence rather than marking unknown as absent.

### Exact source locator dictionary

- ACCOUNT = [app/src/main/kotlin/com/rafgittools/core/security/MultiAccountManager.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/core/security/MultiAccountManager.kt) (blob 95ad8c988157d0d5e261dd2bab040f9fa76393c9)
- ACT = [AGENTS.md](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/AGENTS.md) (blob 01cb3ed2383f14c0c295537b4e5993b0e6e26d97)
- ANSI = [app/src/main/kotlin/com/rafgittools/terminal/AnsiOutputProcessor.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/terminal/AnsiOutputProcessor.kt) (blob eb2b5c3bcc8d2935181917c4f6f8f34e610e12b5)
- AUTH = [app/src/main/kotlin/com/rafgittools/ui/screens/auth/AuthViewModel.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/ui/screens/auth/AuthViewModel.kt) (blob d531337438a813ee74a5c44c89c02e49dc3b0831)
- AUTHR = [app/src/main/kotlin/com/rafgittools/data/auth/AuthRepository.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/data/auth/AuthRepository.kt) (blob 4ba82af7e8baf89370235c67e160afb45672fd95)
- BENCH = [app/src/main/kotlin/com/rafgittools/benchmark/RafBenchmarkCore.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/benchmark/RafBenchmarkCore.kt) (blob 1d3e5426ddede1fb0733836ff2eea0eac274b6f7)
- BENCHUI = [app/src/main/kotlin/com/rafgittools/RafBenchmarkActivity.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/RafBenchmarkActivity.kt) (blob f600eb1baa65dc99d0c6360a9387a6c1f5f6932e)
- BIO = [app/src/main/kotlin/com/rafgittools/core/security/BiometricAuthManager.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/core/security/BiometricAuthManager.kt) (blob 2dd466e6ae13079044c5ae20c3bff1e2c651bc3d)
- BISECT = [app/src/main/kotlin/com/rafgittools/bisect/BisectManager.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/bisect/BisectManager.kt) (blob 1c4d9eb268b9e156bffb52af12ffadb7cbfa6446)
- BROWSER = [BrowserRaf/internal/br_main.c](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/BrowserRaf/internal/br_main.c) (blob 7b797ebc27336bb7926d11fae603241c23f6ea5b)
- CLOUD = [app/src/main/kotlin/com/rafgittools/ui/screens/setupwizard/GoogleDriveCloudCard.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/ui/screens/setupwizard/GoogleDriveCloudCard.kt) (blob 8e1988e22f33f6d34bf5c3f908501956c70988bf)
- CRED = [app/src/main/kotlin/com/rafgittools/core/security/CredentialManager.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/core/security/CredentialManager.kt) (blob d90a5268702a6ad3c0fce1f93308d2e3e7139aa6)
- CRYPT = [app/src/main/kotlin/com/rafgittools/core/security/EncryptionManager.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/core/security/EncryptionManager.kt) (blob 88c030b00d90a2e861193fdd58c4be085f699b9f)
- CUSTOM = [app/src/main/kotlin/com/rafgittools/ui/theme/CustomTheme.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/ui/theme/CustomTheme.kt) (blob 367721e1653dfa7fe6cec18d7fd665e916fd274f)
- DELIVERY = [scripts/validate_delivery_map.py](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/scripts/validate_delivery_map.py) (blob 08217bd36d1234f3b05e21edcec97125b643bd53)
- DRIVE = [app/src/main/kotlin/com/rafgittools/bridge/DriveStagingGate.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/bridge/DriveStagingGate.kt) (blob c909abfbbcab82f7660a20c2286027f3874b3e21)
- FILES = [app/src/main/kotlin/com/rafgittools/ui/screens/filebrowser/FileBrowserScreen.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/ui/screens/filebrowser/FileBrowserScreen.kt) (blob f6066a8664d1ab7beb5379421fd297cf7b5aba6a)
- FILEVM = [app/src/main/kotlin/com/rafgittools/ui/screens/filebrowser/FileBrowserViewModel.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/ui/screens/filebrowser/FileBrowserViewModel.kt) (blob c1e0ba34a393327832979b61edf10c09be925579)
- FS = [app/src/main/kotlin/com/rafgittools/rafgitfs/sync/RafGitFsGovernedSyncEngine.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/rafgitfs/sync/RafGitFsGovernedSyncEngine.kt) (blob 8d0a87f0e7d7e78256f0bd4333606a828a6f676d)
- GAPI = [app/src/main/kotlin/com/rafgittools/data/github/GithubApiService.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/data/github/GithubApiService.kt) (blob 9001757f7107b2c007b8cdd0dcad7594d087ed49)
- GOV = [app/src/main/kotlin/com/rafgittools/ui/screens/settings/RepositoryGovernanceMutationPlan.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/ui/screens/settings/RepositoryGovernanceMutationPlan.kt) (blob 07fd4f65e6ce626ee9afe5ac322d4980f80c36bb)
- GOVR = [app/src/main/kotlin/com/rafgittools/data/github/RepositoryGovernanceReceiptStore.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/data/github/RepositoryGovernanceReceiptStore.kt) (blob 8ef08836e58c9cd5352439f9db6cd802f352751f)
- GPG = [app/src/main/kotlin/com/rafgittools/security/GpgKeyManager.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/security/GpgKeyManager.kt) (blob 4ce4eaf5b424395c184b42aaeaa5de40f12d8e72)
- GRADLE = [app/build.gradle](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/build.gradle) (blob d7be936522c48de0cc672f56f28b06125fd06f42)
- GREP = [app/src/main/kotlin/com/rafgittools/data/github/GithubRepository.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/data/github/GithubRepository.kt) (blob 08f66b24c75ddb1f896d041c5255f3f788a5a3fb)
- HOME = [app/src/main/kotlin/com/rafgittools/ui/screens/home/HomeScreen.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/ui/screens/home/HomeScreen.kt) (blob 95fd80dee3a395ecec3ec498f21ced8bde1ebf94)
- HOMEVM = [app/src/main/kotlin/com/rafgittools/ui/screens/home/HomeViewModel.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/ui/screens/home/HomeViewModel.kt) (blob 32c922728b5bcac6ba08d05d65f9b0954066fca7)
- INTERCEPT = [app/src/main/kotlin/com/rafgittools/data/auth/AuthInterceptor.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/data/auth/AuthInterceptor.kt) (blob 6958dc246695ed3f33af83ce11c21fc26e96704b)
- ISSUE = [app/src/main/kotlin/com/rafgittools/ui/screens/issues/IssueDetailViewModel.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/ui/screens/issues/IssueDetailViewModel.kt) (blob 312f092ae3989603bd6c8eaa8b62cdc4615be57d)
- ISSUES = [app/src/main/kotlin/com/rafgittools/ui/screens/issues/IssueListViewModel.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/ui/screens/issues/IssueListViewModel.kt) (blob 8bf26070070ab181ac8810e4532a39491313934f)
- JGit = [app/src/main/kotlin/com/rafgittools/data/git/JGitService.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/data/git/JGitService.kt) (blob bd61952b08d2c05d50badc3acba511e7483eb82d)
- LFS = [app/src/main/kotlin/com/rafgittools/gitlfs/LfsManager.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/gitlfs/LfsManager.kt) (blob 62e2f2dfca7b5246bb3dbed31c1dcb99ae24db75)
- LOG = [app/src/main/kotlin/com/rafgittools/core/logging/DiffAuditLogger.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/core/logging/DiffAuditLogger.kt) (blob 245d73edd68dded5d654259f141fb1ecf8063327)
- MIDDLE = [LAB_RAPIDTOOLS_OMEGA/bridge/branch_quality_feedback_v1.mjs](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/LAB_RAPIDTOOLS_OMEGA/bridge/branch_quality_feedback_v1.mjs) (blob 8ef273bc4c001d59d44839009403e9a865591990)
- MOBILE = [configs/rfgittools-mobile-execution-middleware.v1.json](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/configs/rfgittools-mobile-execution-middleware.v1.json) (blob ac8adaf6d2b73502c13440efff6421d1592f3148)
- NET = [app/src/main/kotlin/com/rafgittools/data/network/RetrofitProvider.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/data/network/RetrofitProvider.kt) (blob 14b71d47545b3b30316b44260f320efc27b930d0)
- NOTIF = [app/src/main/kotlin/com/rafgittools/ui/screens/notifications/NotificationsViewModel.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/ui/screens/notifications/NotificationsViewModel.kt) (blob 02c76f1a55b418e908a030f808b7d5d34d52c570)
- OAUTH = [app/src/main/kotlin/com/rafgittools/data/auth/OAuthDeviceFlowManager.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/data/auth/OAuthDeviceFlowManager.kt) (blob ba5f9e5e0e858bc9e6d8eff3b44491e99228326a)
- OBS = [configs/rfgittools-observation-envelope.v1.schema.json](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/configs/rfgittools-observation-envelope.v1.schema.json) (blob 5a4b2277bdfea70758263629435454c611800c2b)
- P33 = [docs/PENDING_33_ITEMS.md](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/docs/PENDING_33_ITEMS.md) (blob 623b03e732d0e622618236ca7033953f3dc80712)
- PAT = [app/src/main/kotlin/com/rafgittools/data/auth/PATScopeInspector.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/data/auth/PATScopeInspector.kt) (blob 34969bb9d617524d1e4afce9e2e35e790264fba0)
- PLATFORM = [app/src/main/kotlin/com/rafgittools/platform/MultiPlatformManager.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/platform/MultiPlatformManager.kt) (blob 6566a5b271f3c82046f6372e96f6d30605a60d44)
- POLICY = [app/src/main/kotlin/com/rafgittools/benchmark/RuntimeCandidatePolicy.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/benchmark/RuntimeCandidatePolicy.kt) (blob 134d808c91c41e338195afd47ff207265ea4cb69)
- PR = [app/src/main/kotlin/com/rafgittools/ui/screens/pullrequests/PullRequestDetailViewModel.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/ui/screens/pullrequests/PullRequestDetailViewModel.kt) (blob a39acd4fc5dae356264f6517ccdacd99604ae68f)
- PRIV = [docs/PRIVACY.md](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/docs/PRIVACY.md) (blob c1ad1ddf7ea9252243b3534f6fced1b48144c3dd)
- PRS = [app/src/main/kotlin/com/rafgittools/ui/screens/pullrequests/PullRequestListViewModel.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/ui/screens/pullrequests/PullRequestListViewModel.kt) (blob 6cf11dd29bb32e9191a21691af16ee41ceff1d42)
- QUEUE = [app/src/main/kotlin/com/rafgittools/offline/OfflineQueue.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/offline/OfflineQueue.kt) (blob 001ec6e2251de0b257d90b1baf86122c0ffb1fb5)
- REALITY = [docs/RAFGITTOOLS_CODE_REALITY_MATRIX.md](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/docs/RAFGITTOOLS_CODE_REALITY_MATRIX.md) (blob 91856109f6b63b5b9e3c9522960deca151dcc202)
- REFRESH = [app/src/main/kotlin/com/rafgittools/data/auth/TokenRefreshManager.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/data/auth/TokenRefreshManager.kt) (blob 79c6ad214d4436a03ae2e5e783bb8f8a8892c1a7)
- RELEASE = [docs/RELEASE_NOTES_NEXT.md](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/docs/RELEASE_NOTES_NEXT.md) (blob 7669fcd785dba397a4ace57b7ce87b56c85d5e8c)
- ROADMAP = [docs/ROADMAP.md](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/docs/ROADMAP.md) (blob 141fc4fbf8e22553b9b905194471dfe8939fc74f)
- ROOM = [app/src/main/kotlin/com/rafgittools/rafgitfs/data/RafGitFsRoomV6.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/rafgitfs/data/RafGitFsRoomV6.kt) (blob 1eaaf0317d856df96a6da7d1b3e2ace7132d287d)
- ROTATE = [app/src/main/kotlin/com/rafgittools/data/auth/SshKeyRotationManager.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/data/auth/SshKeyRotationManager.kt) (blob a0949acda046f8bb2ecc57820cc037fbf6ad0b4f)
- SAF = [app/src/main/kotlin/com/rafgittools/bridge/SafDirectoryIntakeGate.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/bridge/SafDirectoryIntakeGate.kt) (blob e29f0783abcfb59161ea2015006e7686a6a0f00c)
- SETTINGS = [settings.gradle](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/settings.gradle) (blob 14d33b49b2f5e5ead33c8ae3ba171671ab5d3da3)
- SSH = [app/src/main/kotlin/com/rafgittools/core/security/SshKeyManager.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/core/security/SshKeyManager.kt) (blob 38880e1d5c35d52f3acb5d6808922b7d4bd2d3f5)
- SSHSESSION = [app/src/main/kotlin/com/rafgittools/core/security/SshSessionFactory.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/core/security/SshSessionFactory.kt) (blob fcf9b65e59fca922ab1abd2380d02b365fc94ecd)
- STAGE = [app/src/main/kotlin/com/rafgittools/data/git/InteractiveStagingService.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/data/git/InteractiveStagingService.kt) (blob 1e44f6d9cbf3092bd88b431c95ed007124980f7b)
- START = [.github/workflows/START.yml](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/.github/workflows/START.yml) (blob a80ecf22f3917e936ee29f1a06690c633bc2b6bb)
- SYNC = [app/src/main/kotlin/com/rafgittools/offline/BackgroundSyncManager.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/offline/BackgroundSyncManager.kt) (blob ecea21c2028f88b2f0b7d4c94b80f6b849bd018c)
- TERM = [app/src/main/kotlin/com/rafgittools/terminal/TerminalEmulator.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/terminal/TerminalEmulator.kt) (blob 41ef72a957dcc9ec889e6ae7224ced6622a54575)
- TERMUI = [app/src/main/kotlin/com/rafgittools/ui/screens/terminal/TerminalScreen.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/ui/screens/terminal/TerminalScreen.kt) (blob 84616074c67269f735ec17a230c17b93f2deb733)
- TERMVM = [app/src/main/kotlin/com/rafgittools/ui/screens/terminal/TerminalViewModel.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/ui/screens/terminal/TerminalViewModel.kt) (blob bb359b4d6d786eed9971e641af75312a6a2ab865)
- THEME = [app/src/main/kotlin/com/rafgittools/ui/theme/Theme.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/ui/theme/Theme.kt) (blob 9b359ea3d0eeb2f53aaf8a4a9bc0c12292e15069)
- WORKER = [app/src/main/kotlin/com/rafgittools/offline/SyncWorker.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/offline/SyncWorker.kt) (blob 220c09552a1da74581dba1279f905cb9594cf1a0)
- WRITE = [app/src/main/kotlin/com/rafgittools/rafgitfs/write/RafGitFsGithubBranchWriter.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/rafgitfs/write/RafGitFsGithubBranchWriter.kt) (blob 4418e45c80cd90aefe7444afb976b431ce912e44)
- WT = [app/src/main/kotlin/com/rafgittools/worktree/WorktreeManager.kt](https://github.com/rafaelmeloreisnovo/RafGitTools/blob/1328f6edf86f59699251a412c40dbc5e567ebb77/app/src/main/kotlin/com/rafgittools/worktree/WorktreeManager.kt) (blob c3ffaadd641b8001d9a257b6f1c79f6c1d6c0e46)

### Feature-by-feature readback (288 IDs)

| ID | Promise | Original | Source state at observed head | Source + bounded scope |
|---:|---|---|---|---|
| 1 | Clean Architecture implementation | L4 | SOURCE_IMPLEMENTED_SCOPE | GRADLE+HOMEVM: Kotlin/Compose, Hilt/MVVM; conformance not certified |
| 2 | MVVM pattern setup | L4 | SOURCE_IMPLEMENTED_SCOPE | GRADLE+HOMEVM: Kotlin/Compose, Hilt/MVVM; conformance not certified |
| 3 | Dependency injection (Hilt) | L4 | SOURCE_IMPLEMENTED_SCOPE | GRADLE+HOMEVM: Kotlin/Compose, Hilt/MVVM; conformance not certified |
| 4 | Gradle multi-module structure | L4 | NOT_DELIVERED_AS_SPECIFIED | SETTINGS: primary Gradle root includes :app only; separate builds not multi-module app |
| 5 | Build variants configuration | L4 | SOURCE_IMPLEMENTED_SCOPE | GRADLE: flavors/buildTypes; R8 release config separately gated |
| 6 | ProGuard/R8 setup | L4 | SOURCE_IMPLEMENTED_SCOPE | GRADLE: flavors/buildTypes; R8 release config separately gated |
| 7 | Unit test framework | L3 | SOURCE_IMPLEMENTED_SCOPE | START: testDevDebugUnitTest executed at base |
| 8 | Integration test framework | L3 | SOURCE_PARTIAL_OR_ADAPTER | START: assembleDevDebugAndroidTest compiles tests; device execution unobserved |
| 9 | UI test framework | L2 | SOURCE_PARTIAL_OR_ADAPTER | START: assembleDevDebugAndroidTest compiles tests; device execution unobserved |
| 10 | CI/CD pipeline setup | L3 | SOURCE_IMPLEMENTED_SCOPE | START: exact main 10 success / 13 skipped; other workflows separate |
| 11 | Code quality gates | L3 | SOURCE_IMPLEMENTED_SCOPE | START: exact main 10 success / 13 skipped; other workflows separate |
| 12 | Documentation structure | L4 | DOCUMENTED_NOT_EXECUTION | ACT+ROADMAP: docs/authority/license framework; legal validation separate |
| 13 | License metadata review framework | L4 | DOCUMENTED_NOT_EXECUTION | ACT+ROADMAP: docs/authority/license framework; legal validation separate |
| 14 | Logging framework | L3 | SOURCE_PARTIAL_OR_ADAPTER | LOG: diff audit logging; complete coverage unproved |
| 15 | Error handling framework | L3 | SOURCE_PARTIAL_OR_ADAPTER | HOME+GREP: typed errors; fault coverage not established |
| 16 | Network layer setup | L3 | SOURCE_IMPLEMENTED_SCOPE | NET: Retrofit/OkHttp destination gate before token injection |
| 17 | Database layer setup (Room) | L3 | SOURCE_IMPLEMENTED_SCOPE | ROOM+GRADLE: Room V6 source and build configuration; physical migration gate |
| 18 | Security foundation | L3 | SOURCE_PARTIAL_OR_ADAPTER | CRYPT+NET+AUTHR: credential/destination security; threat model gates remain |
| 19 | Git clone (full) | L2 | SOURCE_IMPLEMENTED_SCOPE | JGit: cloneRepository; real disposable remote/device fixture unobserved |
| 20 | Git clone (shallow) | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | JGit: cloneShallow; real disposable remote/device fixture unobserved |
| 21 | Git clone (single branch) | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | JGit: cloneSingleBranch; real disposable remote/device fixture unobserved |
| 22 | Git clone (with submodules) | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | JGit: cloneWithSubmodules; real disposable remote/device fixture unobserved |
| 23 | Git commit (standard) | L2 | SOURCE_IMPLEMENTED_SCOPE | JGit: commit; real disposable remote/device fixture unobserved |
| 24 | Git commit (amend) | L3 / P33 | SOURCE_IMPLEMENTED_SCOPE | JGit: commitAmend; real disposable remote/device fixture unobserved |
| 25 | Interactive staging | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | STAGE: tracked UTF-8 MODIFY hunk, index-only/stale guard; limits retained |
| 26 | Git push | L2 | SOURCE_IMPLEMENTED_SCOPE | JGit: push; real disposable remote/device fixture unobserved |
| 27 | Git pull | L2 | SOURCE_IMPLEMENTED_SCOPE | JGit: pull; real disposable remote/device fixture unobserved |
| 28 | Git fetch | L2 | SOURCE_IMPLEMENTED_SCOPE | JGit: fetch; real disposable remote/device fixture unobserved |
| 29 | Force push with lease | L3 / P33 | SOURCE_IMPLEMENTED_SCOPE | JGit: forcePushWithLease; real disposable remote/device fixture unobserved |
| 30 | Pull with rebase | L3 / P33 | SOURCE_IMPLEMENTED_SCOPE | JGit: pullWithRebase; real disposable remote/device fixture unobserved |
| 31 | Branch create | L2 | SOURCE_IMPLEMENTED_SCOPE | JGit: createBranch; real disposable remote/device fixture unobserved |
| 32 | Branch delete | L2 | SOURCE_IMPLEMENTED_SCOPE | JGit: deleteBranch; real disposable remote/device fixture unobserved |
| 33 | Branch rename | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | JGit: renameBranch; real disposable remote/device fixture unobserved |
| 34 | Branch checkout | L2 | SOURCE_IMPLEMENTED_SCOPE | JGit: checkoutBranch; real disposable remote/device fixture unobserved |
| 35 | Branch merge | L2 | SOURCE_IMPLEMENTED_SCOPE | JGit: merge; real disposable remote/device fixture unobserved |
| 36 | Merge strategies | L3 / P33 | SOURCE_IMPLEMENTED_SCOPE | JGit: mergeWithStrategy; real disposable remote/device fixture unobserved |
| 37 | Git status | L2 | SOURCE_IMPLEMENTED_SCOPE | JGit: getStatus; real disposable remote/device fixture unobserved |
| 38 | Git log | L2 | SOURCE_IMPLEMENTED_SCOPE | JGit: getCommits; real disposable remote/device fixture unobserved |
| 39 | Git diff | L2 | SOURCE_IMPLEMENTED_SCOPE | JGit: getDiff; real disposable remote/device fixture unobserved |
| 40 | Stash operations | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | JGit: stash/listStashes; real disposable remote/device fixture unobserved |
| 41 | Remote management | L2 | SOURCE_IMPLEMENTED_SCOPE | JGit: getRemotes/addRemote; real disposable remote/device fixture unobserved |
| 42 | Git config management | L3 / P33 | SOURCE_IMPLEMENTED_SCOPE | JGit: getGitConfig/setGitConfig/listGitConfig; real disposable remote/device fixture unobserved |
| 43 | File tree view | L2 | SOURCE_PARTIAL_OR_ADAPTER | FILES+FILEVM: hierarchical folder navigation; full expandable tree unspecified |
| 44 | File list view | L2 | SOURCE_IMPLEMENTED_SCOPE | FILES: file list; physical UI unobserved |
| 45 | File content viewer | L2 | SOURCE_IMPLEMENTED_SCOPE | FILES: FileViewer; physical UI unobserved |
| 46 | Syntax highlighting | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | FILES: SyntaxHighlighter.highlight; physical UI unobserved |
| 47 | Line numbers | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | FILES: line gutter; physical UI unobserved |
| 48 | File search | L3 / P33 | SOURCE_IMPLEMENTED_SCOPE | JGit: searchFiles; real disposable remote/device fixture unobserved |
| 49 | Directory navigation | L2 | SOURCE_IMPLEMENTED_SCOPE | FILES: directory navigation; physical UI unobserved |
| 50 | Breadcrumb navigation | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | FILES: BreadcrumbBar; physical UI unobserved |
| 51 | File type icons | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | FILES: getFileIcon; physical UI unobserved |
| 52 | File size display | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | FILES: formatFileSize; physical UI unobserved |
| 53 | Last modified date | L3 / P33 | SOURCE_IMPLEMENTED_SCOPE | JGit: getFileLastModified; real disposable remote/device fixture unobserved |
| 54 | Commit info display | L1 / P33 | SOURCE_PARTIAL_OR_ADAPTER | JGit+P33: commit metadata backend/history; individual UI delivery unverified |
| 55 | Branch selector | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | FILES: branch picker/switchRef; physical UI unobserved |
| 56 | Tag selector | L1 / P33 | SOURCE_PARTIAL_OR_ADAPTER | FILES: tag picker capped at 20 displayed; physical UI unobserved |
| 57 | Repository metadata | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | HOME: repository list with metadata; physical UI unverified |
| 58 | OAuth 2.0 flow | L2 | SOURCE_PARTIAL_OR_ADAPTER | AUTH+OAUTH: OAuth entry/device flow; real configured client/provider pending |
| 59 | Device authorization flow | L1 / P33 | SOURCE_PARTIAL_OR_ADAPTER | AUTH+OAUTH: OAuth entry/device flow; real configured client/provider pending |
| 60 | Personal Access Token | L2 | SOURCE_IMPLEMENTED_SCOPE | AUTH+AUTHR: authenticateWithPat/savePat |
| 61 | Fine-grained PAT support | L1 / P33 | SOURCE_PARTIAL_OR_ADAPTER | PAT: fine-grained endpoint probes; full permission matrix unproved |
| 62 | Token secure storage | L3 | SOURCE_IMPLEMENTED_SCOPE | AUTHR+CRYPT: credential/session/encryption/clearAuthState; device recovery gate |
| 63 | Token refresh mechanism | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | REFRESH+INTERCEPT: capability-aware refresh/reauth; GitHub App live fixture open |
| 64 | SSH key generation | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | SSH: generate/list/import/delete methods; device key store gate |
| 65 | SSH key management | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | SSH: generate/list/import/delete methods; device key store gate |
| 66 | SSH agent integration | L1 / P33 | SOURCE_PARTIAL_OR_ADAPTER | JGit+SSHSESSION: SSH transport != independent ssh-agent integration |
| 67 | Biometric authentication | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | BIO: BiometricPrompt; physical acceptance not run |
| 68 | Multi-account support | L2 / P33 | SOURCE_IMPLEMENTED_SCOPE | ACCOUNT: addAccount/switchAccount; isolation test pending |
| 69 | Account switching | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | ACCOUNT: addAccount/switchAccount; isolation test pending |
| 70 | Session management | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | AUTHR+CRYPT: credential/session/encryption/clearAuthState; device recovery gate |
| 71 | Secure logout | L1 / P33 | SOURCE_IMPLEMENTED_SCOPE | AUTHR+CRYPT: credential/session/encryption/clearAuthState; device recovery gate |
| 72 | Credential encryption | L3 | SOURCE_IMPLEMENTED_SCOPE | AUTHR+CRYPT: credential/session/encryption/clearAuthState; device recovery gate |
| 73 | REST API v3 client | L1 | SOURCE_IMPLEMENTED_SCOPE | GAPI: Retrofit REST endpoints |
| 74 | GraphQL API v4 client | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 75 | Rate limiting handling | L1 | SOURCE_PARTIAL_OR_ADAPTER | GREP: provider pages/partial states; rate limit matrix pending |
| 76 | Pagination support | L1 | SOURCE_IMPLEMENTED_SCOPE | GAPI+GREP: page/per_page and live pagination, completion bound to exhaustion |
| 77 | Error handling | L1 | SOURCE_PARTIAL_OR_ADAPTER | INTERCEPT+GREP: auth retry/errors; full backoff/rate limit semantics unproved |
| 78 | Retry mechanisms | L1 | SOURCE_PARTIAL_OR_ADAPTER | INTERCEPT+GREP: auth retry/errors; full backoff/rate limit semantics unproved |
| 79 | Request caching | L1 | SOURCE_PARTIAL_OR_ADAPTER | GREP: cache path present; no cached success for live org |
| 80 | ETag support | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 81 | Conditional requests | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 82 | Webhook handling | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI: webhook CRUD/ping; receiving/verification service unproved |
| 83 | API versioning | L1 | SOURCE_PARTIAL_OR_ADAPTER | PAT: API version in scope probe; not all requests audited |
| 84 | Request signing | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 85 | Response validation | L1 | SOURCE_PARTIAL_OR_ADAPTER | GREP+NET: typed models/destination guard; exhaustive response validation unproved |
| 86 | Offline queue | L1 | SOURCE_PARTIAL_OR_ADAPTER | QUEUE+SYNC+WORKER: persisted queue and worker; dequeue-before-execute crash window |
| 87 | Background sync | L1 | SOURCE_PARTIAL_OR_ADAPTER | QUEUE+SYNC+WORKER: persisted queue and worker; dequeue-before-execute crash window |
| 88 | Network state handling | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 89 | Certificate pinning | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 90 | API analytics | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 91 | Issue listing | L1 | SOURCE_IMPLEMENTED_SCOPE | ISSUES+GAPI: list flow |
| 92 | Issue detail view | L1 | SOURCE_IMPLEMENTED_SCOPE | ISSUE+GAPI: detail and addComment flow |
| 93 | Issue creation | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI: endpoint/model support; complete UI/permission/negative cases unproved |
| 94 | Issue editing | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI: endpoint/model support; complete UI/permission/negative cases unproved |
| 95 | Issue commenting | L1 | SOURCE_IMPLEMENTED_SCOPE | ISSUE+GAPI: detail and addComment flow |
| 96 | Issue reactions | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI: endpoint/model support; complete UI/permission/negative cases unproved |
| 97 | Issue labels | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI: endpoint/model support; complete UI/permission/negative cases unproved |
| 98 | Issue milestones | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI: endpoint/model support; complete UI/permission/negative cases unproved |
| 99 | Issue assignments | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI: endpoint/model support; complete UI/permission/negative cases unproved |
| 100 | Issue templates | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 101 | Issue search | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI: endpoint/model support; complete UI/permission/negative cases unproved |
| 102 | Issue filters | L1 | SOURCE_IMPLEMENTED_SCOPE | ISSUES: setFilter |
| 103 | Issue sorting | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 104 | Issue pinning | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 105 | Issue locking | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 106 | Issue transfer | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 107 | Issue linking | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 108 | Issue timeline | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 109 | PR listing | L1 | SOURCE_IMPLEMENTED_SCOPE | PRS+GAPI: list/filter |
| 110 | PR detail view | L1 | SOURCE_IMPLEMENTED_SCOPE | PR+GAPI: detail tabs |
| 111 | PR creation | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI+GOV: create/merge/review/governance surfaces; method-specific UI/provider authority unproved |
| 112 | PR editing | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 113 | PR merge (merge commit) | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI+GOV: create/merge/review/governance surfaces; method-specific UI/provider authority unproved |
| 114 | PR merge (squash) | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI+GOV: create/merge/review/governance surfaces; method-specific UI/provider authority unproved |
| 115 | PR merge (rebase) | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI+GOV: create/merge/review/governance surfaces; method-specific UI/provider authority unproved |
| 116 | PR draft mode | L1 | SOURCE_PARTIAL_OR_ADAPTER | WRITE: governed openPullRequest path; exact target/provider fixture pending |
| 117 | PR auto-merge | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 118 | PR templates | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 119 | PR checks status | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 120 | PR required reviews | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI+GOV: create/merge/review/governance surfaces; method-specific UI/provider authority unproved |
| 121 | PR review requests | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI+GOV: create/merge/review/governance surfaces; method-specific UI/provider authority unproved |
| 122 | PR file changes | L1 | SOURCE_IMPLEMENTED_SCOPE | PR+GAPI: files/commits/comments read surface |
| 123 | PR commits view | L1 | SOURCE_IMPLEMENTED_SCOPE | PR+GAPI: files/commits/comments read surface |
| 124 | PR conversation | L1 | SOURCE_IMPLEMENTED_SCOPE | PR+GAPI: files/commits/comments read surface |
| 125 | PR conflict detection | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI+GOV: create/merge/review/governance surfaces; method-specific UI/provider authority unproved |
| 126 | PR linked issues | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 127 | Inline comments | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI: review/comment read and createReview endpoint; complete interaction unproved |
| 128 | Review suggestions | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 129 | Review approval | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI: review/comment read and createReview endpoint; complete interaction unproved |
| 130 | Changes requested | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI: review/comment read and createReview endpoint; complete interaction unproved |
| 131 | Multi-line comments | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 132 | Suggested changes | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 133 | Batch comments | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 134 | Review threads | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI: review/comment read and createReview endpoint; complete interaction unproved |
| 135 | Push notifications | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 136 | In-app notifications | L1 | SOURCE_IMPLEMENTED_SCOPE | NOTIF+GAPI: loadNotifications/toggleShowAll/markAsRead |
| 137 | Notification filters | L1 | SOURCE_IMPLEMENTED_SCOPE | NOTIF+GAPI: loadNotifications/toggleShowAll/markAsRead |
| 138 | Notification grouping | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 139 | Notification threads | L1 | SOURCE_PARTIAL_OR_ADAPTER | GAPI: thread mark-read endpoint; threaded UI unproved |
| 140 | Notification muting | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 141 | Custom notification rules | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 142 | Notification scheduling | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 143 | Do not disturb | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 144 | Read/unread tracking | L1 | SOURCE_IMPLEMENTED_SCOPE | NOTIF+GAPI: loadNotifications/toggleShowAll/markAsRead |
| 145 | Terminal emulator core | L1 | SOURCE_PARTIAL_OR_ADAPTER | TERM+TERMVM: bounded executor, not general shell/terminal |
| 146 | PTY support | L1 | NOT_DELIVERED_AS_SPECIFIED | TERM: no full PTY/VT100 in active terminal |
| 147 | Shell integration | L1 | SOURCE_PARTIAL_OR_ADAPTER | TERM+TERMVM: bounded executor, not general shell/terminal |
| 148 | ANSI color support | L1 | SOURCE_PARTIAL_OR_ADAPTER | ANSI+TERMUI: basic foreground parser; all SGR not demonstrated in active UI |
| 149 | 256-color support | L1 | NOT_DELIVERED_AS_SPECIFIED | ANSI: 16 standard/bright colors; 256/truecolor not handled |
| 150 | True color support | L1 | NOT_DELIVERED_AS_SPECIFIED | ANSI: 16 standard/bright colors; 256/truecolor not handled |
| 151 | Unicode support | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 152 | Font rendering | L1 | SOURCE_IMPLEMENTED_SCOPE | TERMVM+TERMUI: Compose text/input/lines/history; physical terminal semantics separate |
| 153 | Keyboard input | L1 | SOURCE_IMPLEMENTED_SCOPE | TERMVM+TERMUI: Compose text/input/lines/history; physical terminal semantics separate |
| 154 | Copy/paste support | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 155 | Scrollback buffer | L1 | SOURCE_IMPLEMENTED_SCOPE | TERMVM+TERMUI: Compose text/input/lines/history; physical terminal semantics separate |
| 156 | Terminal multiplexing | L1 | NOT_DELIVERED_AS_SPECIFIED | TERM: bounded executor not PTY multiplex/resize |
| 157 | Session persistence | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 158 | Git CLI integration | L1 | SOURCE_PARTIAL_OR_ADAPTER | TERM+TERMVM: bounded executor, not general shell/terminal |
| 159 | Command history | L1 | SOURCE_IMPLEMENTED_SCOPE | TERMVM+TERMUI: Compose text/input/lines/history; physical terminal semantics separate |
| 160 | Tab completion | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 161 | Environment variables | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 162 | Terminal resize | L1 | NOT_DELIVERED_AS_SPECIFIED | TERM: bounded executor not PTY multiplex/resize |
| 163 | Interactive rebase | L1 | SOURCE_PARTIAL_OR_ADAPTER | JGit: basic rebase/cherry-pick; interactive/onto/range unproved |
| 164 | Rebase --onto | L1 | SOURCE_PARTIAL_OR_ADAPTER | JGit: basic rebase/cherry-pick; interactive/onto/range unproved |
| 165 | Rebase continue/skip/abort | L1 | SOURCE_IMPLEMENTED_SCOPE | JGit: rebaseContinue/rebaseAbort/rebaseSkip; real disposable remote/device fixture unobserved |
| 166 | Cherry-pick single | L3 | SOURCE_IMPLEMENTED_SCOPE | JGit: cherryPick; real disposable remote/device fixture unobserved |
| 167 | Cherry-pick range | L3 | SOURCE_PARTIAL_OR_ADAPTER | JGit: basic rebase/cherry-pick; interactive/onto/range unproved |
| 168 | Tag creation (annotated) | L1 | SOURCE_IMPLEMENTED_SCOPE | JGit: createAnnotatedTag; real disposable remote/device fixture unobserved |
| 169 | Tag creation (lightweight) | L1 | SOURCE_IMPLEMENTED_SCOPE | JGit: createLightweightTag; real disposable remote/device fixture unobserved |
| 170 | Tag signing (GPG) | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 171 | Submodule add | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 172 | Submodule update | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 173 | Submodule sync | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 174 | Git LFS install | L1 | SOURCE_PARTIAL_OR_ADAPTER | LFS: external git-lfs adapter; binary/remote fixture unverified |
| 175 | Git LFS track | L1 | SOURCE_PARTIAL_OR_ADAPTER | LFS: external git-lfs adapter; binary/remote fixture unverified |
| 176 | Git LFS fetch/pull | L1 | SOURCE_PARTIAL_OR_ADAPTER | LFS: external git-lfs adapter; binary/remote fixture unverified |
| 177 | Worktree add | L1 | SOURCE_PARTIAL_OR_ADAPTER | WT: worktree adapter; real filesystem gate |
| 178 | Worktree list/remove | L1 | SOURCE_PARTIAL_OR_ADAPTER | WT: worktree adapter; real filesystem gate |
| 179 | Git bisect | L1 | SOURCE_PARTIAL_OR_ADAPTER | BISECT: bisect adapter; actual Git fixture |
| 180 | Git blame | L3 | SOURCE_IMPLEMENTED_SCOPE | JGit: blame; real disposable remote/device fixture unobserved |
| 181 | SSH key generation (RSA) | L1 | SOURCE_IMPLEMENTED_SCOPE | SSH: RSA/ED25519/ECDSA/passphrase/import/public export; device/private backup gate |
| 182 | SSH key generation (Ed25519) | L1 | SOURCE_IMPLEMENTED_SCOPE | SSH: RSA/ED25519/ECDSA/passphrase/import/public export; device/private backup gate |
| 183 | SSH key generation (ECDSA) | L1 | SOURCE_IMPLEMENTED_SCOPE | SSH: RSA/ED25519/ECDSA/passphrase/import/public export; device/private backup gate |
| 184 | SSH key passphrase | L1 | SOURCE_IMPLEMENTED_SCOPE | SSH: RSA/ED25519/ECDSA/passphrase/import/public export; device/private backup gate |
| 185 | SSH key import | L1 | SOURCE_IMPLEMENTED_SCOPE | SSH: RSA/ED25519/ECDSA/passphrase/import/public export; device/private backup gate |
| 186 | SSH key export | L1 | SOURCE_IMPLEMENTED_SCOPE | SSH: RSA/ED25519/ECDSA/passphrase/import/public export; device/private backup gate |
| 187 | SSH known hosts | L1 | SOURCE_PARTIAL_OR_ADAPTER | SSHSESSION: known_hosts option; accept-new needs changed-host/TOFU falsifier |
| 188 | SSH agent forwarding | L1 | NOT_DELIVERED_AS_SPECIFIED | SSHSESSION: agent forwarding not demonstrated by audited transport |
| 189 | GPG key generation | L1 | SOURCE_PARTIAL_OR_ADAPTER | GPG: gpg generate/import/export/verify adapter; binary fixture open |
| 190 | GPG key import | L1 | SOURCE_PARTIAL_OR_ADAPTER | GPG: gpg generate/import/export/verify adapter; binary fixture open |
| 191 | GPG key export | L1 | SOURCE_PARTIAL_OR_ADAPTER | GPG: gpg generate/import/export/verify adapter; binary fixture open |
| 192 | GPG subkey management | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 193 | GPG commit signing | L1 | SOURCE_PARTIAL_OR_ADAPTER | GPG: signData adapter; commit/tag signing not established |
| 194 | GPG tag signing | L1 | SOURCE_PARTIAL_OR_ADAPTER | GPG: signData adapter; commit/tag signing not established |
| 195 | GPG signature verification | L1 | SOURCE_PARTIAL_OR_ADAPTER | GPG: gpg generate/import/export/verify adapter; binary fixture open |
| 196 | Key rotation policies | L1 | SOURCE_PARTIAL_OR_ADAPTER | ROTATE: key rotation flow; live provider/rollback fixture pending |
| 197 | Hardware key support | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 198 | Key backup/restore | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 199 | GitLab API integration | L1 | SOURCE_PARTIAL_OR_ADAPTER | PLATFORM: GitLab/Bitbucket/Gitea/Forgejo/Azure repository adapters; parity not proved |
| 200 | Bitbucket API integration | L1 | SOURCE_PARTIAL_OR_ADAPTER | PLATFORM: GitLab/Bitbucket/Gitea/Forgejo/Azure repository adapters; parity not proved |
| 201 | Gitea API integration | L1 | SOURCE_PARTIAL_OR_ADAPTER | PLATFORM: GitLab/Bitbucket/Gitea/Forgejo/Azure repository adapters; parity not proved |
| 202 | Gogs API integration | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 203 | Azure DevOps integration | L1 | SOURCE_PARTIAL_OR_ADAPTER | PLATFORM: GitLab/Bitbucket/Gitea/Forgejo/Azure repository adapters; parity not proved |
| 204 | AWS CodeCommit | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 205 | Custom Git server | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 206 | Self-hosted GitLab | L1 | SOURCE_PARTIAL_OR_ADAPTER | PLATFORM: GitLab/Bitbucket/Gitea/Forgejo/Azure repository adapters; parity not proved |
| 207 | GitHub Enterprise | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 208 | Platform switching | L1 | SOURCE_PARTIAL_OR_ADAPTER | PLATFORM: GitLab/Bitbucket/Gitea/Forgejo/Azure repository adapters; parity not proved |
| 209 | Unified repository view | L1 | SOURCE_PARTIAL_OR_ADAPTER | PLATFORM: GitLab/Bitbucket/Gitea/Forgejo/Azure repository adapters; parity not proved |
| 210 | Cross-platform search | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 211 | Multi-platform notifications | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 212 | Platform-specific features | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 213 | Migration tools | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 214 | Repository mirroring | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 215 | Fork sync | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 216 | Upstream tracking | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 217 | Material Design 3 | L3 | SOURCE_IMPLEMENTED_SCOPE | THEME+CUSTOM: Material 3/dynamic/AMOLED/custom definitions; device UX gate |
| 218 | Dynamic colors | L3 | SOURCE_IMPLEMENTED_SCOPE | THEME+CUSTOM: Material 3/dynamic/AMOLED/custom definitions; device UX gate |
| 219 | Dark/Light theme | L3 | SOURCE_IMPLEMENTED_SCOPE | THEME+CUSTOM: Material 3/dynamic/AMOLED/custom definitions; device UX gate |
| 220 | AMOLED black theme | L1 | SOURCE_IMPLEMENTED_SCOPE | THEME+CUSTOM: Material 3/dynamic/AMOLED/custom definitions; device UX gate |
| 221 | Custom themes | L1 | SOURCE_IMPLEMENTED_SCOPE | THEME+CUSTOM: Material 3/dynamic/AMOLED/custom definitions; device UX gate |
| 222 | Theme scheduling | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 223 | Gesture navigation | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 224 | Pull to refresh | L1 | SOURCE_PARTIAL_OR_ADAPTER | HOME+FILES: refresh/empty/error/loading/scrolling; storage hidden on GitHub errors |
| 225 | Swipe actions | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 226 | Bottom sheet dialogs | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 227 | Smooth animations | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 228 | Skeleton screens | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 229 | Error states | L1 | SOURCE_PARTIAL_OR_ADAPTER | HOME+FILES: refresh/empty/error/loading/scrolling; storage hidden on GitHub errors |
| 230 | Empty states | L1 | SOURCE_PARTIAL_OR_ADAPTER | HOME+FILES: refresh/empty/error/loading/scrolling; storage hidden on GitHub errors |
| 231 | Loading indicators | L1 | SOURCE_PARTIAL_OR_ADAPTER | HOME+FILES: refresh/empty/error/loading/scrolling; storage hidden on GitHub errors |
| 232 | Haptic feedback | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 233 | Edge-to-edge display | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 234 | Predictive back | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 235 | App startup optimization | L1 | TARGET_NOT_MEASURED | BENCH+GRADLE: optimization/KPI requires device profile or release evidence, not build |
| 236 | Cold start < 2s | L1 | TARGET_NOT_MEASURED | BENCH+GRADLE: optimization/KPI requires device profile or release evidence, not build |
| 237 | Memory optimization | L1 | TARGET_NOT_MEASURED | BENCH+GRADLE: optimization/KPI requires device profile or release evidence, not build |
| 238 | Memory leak detection | L1 | TARGET_NOT_MEASURED | BENCH+GRADLE: optimization/KPI requires device profile or release evidence, not build |
| 239 | CPU optimization | L1 | TARGET_NOT_MEASURED | BENCH+GRADLE: optimization/KPI requires device profile or release evidence, not build |
| 240 | Battery optimization | L1 | TARGET_NOT_MEASURED | BENCH+GRADLE: optimization/KPI requires device profile or release evidence, not build |
| 241 | Network optimization | L1 | TARGET_NOT_MEASURED | BENCH+GRADLE: optimization/KPI requires device profile or release evidence, not build |
| 242 | Image optimization | L1 | TARGET_NOT_MEASURED | BENCH+GRADLE: optimization/KPI requires device profile or release evidence, not build |
| 243 | List virtualization | L1 | SOURCE_PARTIAL_OR_ADAPTER | HOME+FILES: refresh/empty/error/loading/scrolling; storage hidden on GitHub errors |
| 244 | Database optimization | L1 | TARGET_NOT_MEASURED | BENCH+GRADLE: optimization/KPI requires device profile or release evidence, not build |
| 245 | Background tasks | L1 | SOURCE_PARTIAL_OR_ADAPTER | WORKER: WorkManager worker exists; restart/idempotency risk |
| 246 | Frame rate optimization | L1 | TARGET_NOT_MEASURED | BENCH+GRADLE: optimization/KPI requires device profile or release evidence, not build |
| 247 | Jank detection | L1 | TARGET_NOT_MEASURED | BENCH+GRADLE: optimization/KPI requires device profile or release evidence, not build |
| 248 | ANR prevention | L1 | TARGET_NOT_MEASURED | BENCH+GRADLE: optimization/KPI requires device profile or release evidence, not build |
| 249 | APK size optimization | L1 | TARGET_NOT_MEASURED | BENCH+GRADLE: optimization/KPI requires device profile or release evidence, not build |
| 250 | ProGuard optimization | L1 | TARGET_NOT_MEASURED | BENCH+GRADLE: optimization/KPI requires device profile or release evidence, not build |
| 251 | Baseline Profiles | L1 | TARGET_NOT_MEASURED | BENCH+GRADLE: optimization/KPI requires device profile or release evidence, not build |
| 252 | Benchmarking suite | L1 | SOURCE_IMPLEMENTED_SCOPE | BENCH+BENCHUI+POLICY: workers/buffers/workload/candidate policy; actual handset measurements absent |
| 253 | Unit test coverage > 80% | L1 | TARGET_NOT_MEASURED | START: unit tasks not coverage >80%; coverage report not recovered |
| 254 | Integration testing | L1 | SOURCE_PARTIAL_OR_ADAPTER | START: build/test gates exist; named independent device/coverage/visual outcome unobserved |
| 255 | UI testing (Compose) | L1 | SOURCE_PARTIAL_OR_ADAPTER | START: build/test gates exist; named independent device/coverage/visual outcome unobserved |
| 256 | End-to-end testing | L1 | SOURCE_PARTIAL_OR_ADAPTER | START: build/test gates exist; named independent device/coverage/visual outcome unobserved |
| 257 | Performance testing | L1 | SOURCE_PARTIAL_OR_ADAPTER | BENCH+START: benchmark lifecycle CI, not physical performance |
| 258 | Security testing | L1 | SOURCE_IMPLEMENTED_SCOPE | START: CodeQL, deterministic anti-regression and bounded adversarial tests; not whole-product proof |
| 259 | Accessibility testing | L1 | SOURCE_PARTIAL_OR_ADAPTER | START: build/test gates exist; named independent device/coverage/visual outcome unobserved |
| 260 | Localization testing | L1 | SOURCE_PARTIAL_OR_ADAPTER | START: build/test gates exist; named independent device/coverage/visual outcome unobserved |
| 261 | Compatibility testing | L1 | SOURCE_PARTIAL_OR_ADAPTER | START: build/test gates exist; named independent device/coverage/visual outcome unobserved |
| 262 | Regression testing | L1 | SOURCE_IMPLEMENTED_SCOPE | START: CodeQL, deterministic anti-regression and bounded adversarial tests; not whole-product proof |
| 263 | Smoke testing | L1 | SOURCE_PARTIAL_OR_ADAPTER | START: build/test gates exist; named independent device/coverage/visual outcome unobserved |
| 264 | Fuzzing | L1 | SOURCE_IMPLEMENTED_SCOPE | START: CodeQL, deterministic anti-regression and bounded adversarial tests; not whole-product proof |
| 265 | Penetration testing | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 266 | Code coverage reporting | L1 | TARGET_NOT_MEASURED | START: unit tasks not coverage >80%; coverage report not recovered |
| 267 | Test automation (CI) | L1 | SOURCE_IMPLEMENTED_SCOPE | START: CodeQL, deterministic anti-regression and bounded adversarial tests; not whole-product proof |
| 268 | Device farm testing | L1 | SOURCE_PARTIAL_OR_ADAPTER | START: build/test gates exist; named independent device/coverage/visual outcome unobserved |
| 269 | Mutation testing | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 270 | Visual regression | L1 | SOURCE_PARTIAL_OR_ADAPTER | START: build/test gates exist; named independent device/coverage/visual outcome unobserved |
| 271 | Play Store listing | L1 | RELEASE_EVIDENCE_OPEN | START: release lane skipped; distribution/telemetry not established |
| 272 | App screenshots | L1 | RELEASE_EVIDENCE_OPEN | START: release lane skipped; distribution/telemetry not established |
| 273 | Feature graphic | L1 | RELEASE_EVIDENCE_OPEN | START: release lane skipped; distribution/telemetry not established |
| 274 | App description | L1 | RELEASE_EVIDENCE_OPEN | START: release lane skipped; distribution/telemetry not established |
| 275 | Release notes | L1 | DOCUMENTED_NOT_EXECUTION | RELEASE: release notes artifact, not signed release |
| 276 | Version management | L1 | SOURCE_IMPLEMENTED_SCOPE | GRADLE: versionCode validation and versionName |
| 277 | Changelog generation | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 278 | Privacy policy | L4 | DOCUMENTED_NOT_EXECUTION | PRIV: policy document; no legal or runtime conformance promotion |
| 279 | Terms of service | L1 | HISTORICAL_LEVEL_RETAINED_NOT_RECONCILED | ROADMAP: Item-specific current evidence not recovered; retain original label and requirements; no absence or delivery inferred |
| 280 | App signing | L1 | SOURCE_PARTIAL_OR_ADAPTER | GRADLE+START: signing config; signed release job skipped |
| 281 | Beta testing (internal) | L1 | RELEASE_EVIDENCE_OPEN | START: release lane skipped; distribution/telemetry not established |
| 282 | Beta testing (closed) | L1 | RELEASE_EVIDENCE_OPEN | START: release lane skipped; distribution/telemetry not established |
| 283 | Beta testing (open) | L1 | RELEASE_EVIDENCE_OPEN | START: release lane skipped; distribution/telemetry not established |
| 284 | Staged rollout | L1 | RELEASE_EVIDENCE_OPEN | START: release lane skipped; distribution/telemetry not established |
| 285 | Crash reporting setup | L1 | RELEASE_EVIDENCE_OPEN | START: release lane skipped; distribution/telemetry not established |
| 286 | Analytics setup | L1 | RELEASE_EVIDENCE_OPEN | START: release lane skipped; distribution/telemetry not established |
| 287 | A/B testing setup | L1 | RELEASE_EVIDENCE_OPEN | START: release lane skipped; distribution/telemetry not established |
| 288 | In-app review | L1 | RELEASE_EVIDENCE_OPEN | START: release lane skipped; distribution/telemetry not established |

## Existing pipeline

Reuse START 00 plan → 01 topology → 02 coherence → 03 Python → 04 federation → 05 docs → 06 Android → 07 security → 09 receipt and Middlefield scoped tests. No new workflow or dependency. Read candidate-specific job/step outcomes and preserve failures/skips. No automatic merge. Given main protected=false, keep the candidate branch isolated; draft/merge promotion is blocked pending enforcement decision.

R3: F_ok=base job evidence, bounded matrix, two false positives corrected locally; F_gap=Android device, #876 red, provider enforcement, individual test coverage, unresolved historical rows, dependency failure, hardware/release gates; F_next=readback candidate + exact-head CI then prioritize P0 gates.

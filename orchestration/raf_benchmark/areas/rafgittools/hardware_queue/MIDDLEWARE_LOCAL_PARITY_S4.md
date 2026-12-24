# Middleware local parity gate — S4
State: HOST_TESTED_SCOPED for specific modules, Android and hosted Auth NOT_RUN; claim_allowed=false.

## Operator paths
1. Existing benchmark runner: authenticate with a paired Supabase Auth user and start middleware.py --authorize-session --minutes 30. No remote arbitrary code. Prior pending view and lifecycle events remain.
2. In another local terminal, start lab_console.py; it emits one private loopback URL with an ephemeral token. Open that URL in Firefox or use the new Raf Benchmark card in the APK candidate. Keep the token private; stop the console when finished. No automatic model data transfer. Browser reload requires the original URL because the token is intentionally removed from the address.
3. Optional local model: run an already authorized llama.cpp/llamaRafaelia OpenAI-compatible server on 127.0.0.1, then start lab_console.py --model-port PORT --model MODEL. Model prompts are explicit; replies are text only, never executable jobs. Existing RafBridgeActivity remains separately reachable. No API key in APK, no ChatGPT UI automation. The console is a browser-compatible new view, not an integrated GeckoView engine or an import of private HTML.
4. Real device receipts: stored locally and returned to the owner-scoped Supabase mailbox. An authorized operator can archive real receipts to private Drive after verifying exact hashes. Automatic Drive sync and distributed multi-device lease are NOT_IMPLEMENTED.
5. No SDK available in host test environment; full Android build and device launch remain gates. No changes to Manifest permissions or existing benchmark behavior; new UI card opens only a validated 127.0.0.1 URL or the existing model bridge with explicit user click. The default browser must be trusted.

## Tests reproduced on local host
- python3 supabase_native_selftest.py: actual C compile and native compute, simulated transport. Two jobs; first upload failure preserves exact local receipt, next session returns it and second job; replay skipped; wrong owner and corrupt remote receipt rejected. Checksums 371295676 and 1189269740156. Not a live API/device test.
- python3 lab_console_test.py: nine HTTP cases with actual loopback server and synthetic model response: auth, origin, host, receipt hash, prompt, unexpected fields and unknown route. Not Firefox rendering or real inference proof.
- kotlinc app/src/main/kotlin/com/rafgittools/benchmark/LabConsoleRoute.kt tests/runtime-policy/LabConsoleRouteSelftest.kt -include-runtime -d route.jar; java -jar route.jar: 12 JVM checks. Android Activity not compiled here.
- Database operator validated owner-positive and cross-owner-negative using temporary synthetic identities inside rollback transaction; no real Auth account created. Production requests remain unpaired until verified owner authorizes pairing. No actual API login or hardware attestation.

Rollback: close local sessions, leave this PR draft or revert additive commits without erasing prior receipts. Preserve private source paths outside public repo. No automatic release/merge.

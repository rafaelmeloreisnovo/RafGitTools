# Termux bootstrap Ninja adapter — candidate
Producer: https://github.com/rafaelmeloreisnovo/termux-app-rafacodephi/commit/5b1abab199e64a05631baebf77d58026545eff4b
Run `sh scripts/termux/build_bootstrap_ninja.sh /path/to/clean/termux-app-rafacodephi` with the producer candidate checked out at the exact pin. No download or checkout mutation is performed. GNU Make invokes Ninja with canonical producer flags, builds both ARM ABIs, and verifies their controller ELF files. The wrapper emits file hashes; no APK/ZIP installation, signing, or publish step occurs. The fork ninja_Rafcode and its authorial license boundary remain unchanged.
This is distinct from the existing ApkC/RAFB bridge. Scope is host build/static ELF only. Acceptance requires exact-source host build, repeat/no-op and header rebuild, negative ABI tests and device receipts for any runtime claim. Rollback: do not promote the isolated candidate; keep existing build path. claim_allowed=false.

Successor: producer pin updated after fixture exposed existing Android PIE interpreter. The consumer uses a fresh ignored build directory per invocation; incremental operation is available via the producer Make target. Outputs and hashes are local only; Android linker use is reported by the producer verifier.

Receipt-only producer successor: https://github.com/rafaelmeloreisnovo/termux-app-rafacodephi/blob/5b1abab199e64a05631baebf77d58026545eff4b/001_PONTEIRO/receipts/MU-BOOTSTRAP-NINJA-20261130-S1.json. Host fixture only; actual producer/controller and consumer end-to-end are NOT_RUN. Fail closed if git status itself fails.

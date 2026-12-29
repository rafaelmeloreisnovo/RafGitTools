# Scoped Drive sandbox V1 — review only

Extends the existing Agent Workspace, Private Sandbox Exchange and Drive indexer.
GitHub is source/test authority; Drive is private custody; Supabase is audit/queue
authority only after authenticated integration. Mapa governs federated routing.
No private Drive ID, account, corpus, token or receipt is committed here.

## Implemented candidate
- Existing Android activity retains its V1 proposal path; new checkbox panel
  exports a separate metadata-only plan via SAF.
- Hosted Python stdlib worker reads only Drive files.list under an operator
  configured root alias. Fixed operations LIST/TREE/FIND_NAME/INDEX_LEXICAL_NAME.
  No shell, content downloads, shortcut traversal or Git mutation.
- Trusted host approval binds the canonical plan hash and exact root binding;
  HMAC is a broker authentication mechanism, not a device/user signature.
- One-time local SQLite claim, bounded scan, private exclusive result/receipt,
  readback and fail-closed reconciliation. Never silently rerun claimed work.
  Checks expiry before/after each page; 120-second traversal budget plus one
  bounded in-flight request. No remote write or automatic renewal.
- Offline preparation is not approval or execution; expiry and root are checked
  again before use. Drive listing is a non-atomic observation, not full coverage.

## Private operator setup (not public Actions)
Use a private host directory mode 0700 outside Git, with umask 077.
Supply a short-lived Drive read-only OAuth token through the host's credential
manager and a separate random 32-byte-or-longer HMAC key as environment variables
RAF_DRIVE_READ_TOKEN and RAF_BROKER_HMAC_HEX. Do not save secrets in a file,
APK, logs, Drive or GitHub. The host must be trusted and enforce least privilege;
the code cannot verify a token's scope or provision a secure host.
Private config format: {"roots":{"example":"OPERATOR_SELECTED_FOLDER_ID"}}.
Read the APK-exported plan with inspect, review the root binding against the
actual provider, then explicitly authorize its exact digest using approve.

    python3 LAB_RAPIDTOOLS_OMEGA/bridge/scoped_drive_worker_v1.py inspect PLAN CONFIG --private-dir PRIVATE
    python3 LAB_RAPIDTOOLS_OMEGA/bridge/scoped_drive_worker_v1.py approve PLAN CONFIG --private-dir PRIVATE --confirm-digest EXACT_SHA256
    python3 LAB_RAPIDTOOLS_OMEGA/bridge/scoped_drive_worker_v1.py run PLAN CONFIG --private-dir PRIVATE --approval APPROVAL_FILE

Only synthetic tests are appropriate in public GitHub CI:
    python3 -I -B -m unittest discover -s LAB_RAPIDTOOLS_OMEGA/bridge/tests -p test_scoped_drive_worker_v1.py -v

## Remaining gates (not deployed)
1. Authenticated phone approval: enroll device identity or authenticated broker
   session; verify user presence, exact plan + target, revocation, expiry, nonce.
   Checkbox selection is a proposal, not approval. Do not trust an uploaded JSON.
2. Private Supabase queue: inspect existing schema/ACL and writer lease; atomic
   claim/fencing, per-owner RLS, append-only events, no service-role in app.
   Do not repurpose historical ledger. Do not run migrations from this branch.
3. Drive outbox: separately approved destination and append-only upload/readback;
   Supabase and Drive receipts must bind result hash before promotion. LOCAL_READBACK_ONLY
   means neither remote receipt is present. Keep names/IDs/logs private.
4. GitHub changes: separate exact producer repo/base SHA/path/diff/rollback scope,
   existing RafGitFS branch writer; draft PR + provider readback, no direct main
   write. No arbitrary Git shell. No production release from offline artifacts.
5. Background polling/Android WorkManager integration only after authenticated
   broker, bounded lease, explicit schedule/stop and device E2E. No scheduling here.
6. GPT Library enumeration is not a Drive API operation. Requires a separately
   authorized export or ChatGPT file surface; never claim complete library scan.
7. Threat boundary: trusted host key/credential manager, process isolation,
   filesystem ACL, TLS, no public CI output. HMAC/SQLite alone are not an OS sandbox.

Rollback: retain branch and private receipts; disable worker, revoke scoped
credentials if provisioned, reconcile partial claims; use corrective successor.
No deletion/merge/release/ACL change. claim_allowed=false.

# GitHub → Drive custody worker V1 (manual hosted LAB)

Status: candidate, scoped synthetic tests only. claim_allowed=false.
Extends the existing LAB scoped metadata worker without changing the Android app,
Mapa authority, public CI workflows, secrets, or source repositories.

## Contract

One exact GitHub owner/repository, immutable commit SHA, path, Git blob SHA,
byte count (0–4 MiB), explicit Drive folder ID, output basename, expiry and
operator classification OPERATOR_AUTHORIZED_NON_SECRET. No recursion across
repositories, no symlink, submodule, LFS pointer or automatic secret detection.
The operator must verify authority, rights, sensitivity and destination before
confirming the exact plan digest. A hash or CLI confirmation is not remote
identity authentication.

Inspect is offline. Run is a manually approved hosted boundary using Python
stdlib, fixed HTTPS API origins, no redirects, separate scoped credentials from
the trusted host credential manager (RAF_GITHUB_READ_TOKEN, RAF_DRIVE_WRITE_TOKEN).
Never put tokens, private plans, IDs or receipts in Git, public logs, APK or Drive.
Use a private directory outside Git mode 0700. No scheduling or bulk execution.

    python3 LAB_RAPIDTOOLS_OMEGA/bridge/git_drive_custody_v1.py inspect PLAN
    python3 LAB_RAPIDTOOLS_OMEGA/bridge/git_drive_custody_v1.py run PLAN --private-dir PRIVATE --confirm-digest EXACT_SHA256

Plan schema: rafaelia.git-drive-custody/v1; required keys schema, repo, commit,
path, blob, size, folder, name, classification, expires_at (Unix seconds),
claim_allowed=false. Inspect does not authorize or execute.

## Gates

Exact tree traversal at commit (reject non-regular Git objects); Git object ID
and byte count verify source; SHA-256 binds source bytes. Only owner-only My Drive
folders (observed permissions, ownedByMe, shared=false); recheck ACL, expiry
and name before writing. Reserve provider ID, then persist exclusive intent
before upload. Create only, no overwrite or deletion. Read back provider ID,
parent, name, type, size, ACL and actual bytes; compare SHA-256; reject name
ambiguity. Interrupted or failed intent requires manual reconciliation, never
blind retry. Preserve originals and receipts. No claim of atomic cross-provider
transaction, TOCTOU elimination, power-loss durability, live API compatibility,
physical Android execution or full backup.

## Library and project archive boundary

GPT Library is a separate authorized surface; the worker does not enumerate
or delete it. Classify historical items by creation date separately from proven
supersession and active project dependencies. Copy to private quarantine, record
source identity and SHA-256 readback; original retention is independent.
Project attachments/knowledge require their own access and lifecycle authority.
No age-only deletion, no transfer to broader ACL.

## Tests and rollback

    PYTHONPATH=LAB_RAPIDTOOLS_OMEGA/bridge python3 -m unittest discover -s LAB_RAPIDTOOLS_OMEGA/bridge/tests -p test_git_drive_custody_v1.py -v

Only synthetic providers in tests. Live HTTP, ACL enforcement under concurrent
external changes, streaming larger files, Android adapter, and authenticated
cross-platform broker/queue remain pending. Rollback: retain branch and private
receipts, reconcile reserved destination ID, disable worker; append successor.
No force push, deletion, merge, release, or claim promotion.

## Custody clarification (additive)

The earlier prohibition on storing private plans, IDs or receipts in Drive
applies to unapproved or broadly accessible destinations. The established
private custody outbox may hold minimum necessary, explicitly authorized
receipts and source/destination locators after its ACL is checked. Credentials
must never be written to any receipt, Drive folder, Git history or public log.
Historical-source copies do not imply original removal, freed quota, or
project lifecycle changes.

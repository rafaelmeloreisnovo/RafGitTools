# Federated GitHub tree inventory V2

Scope: GitHub tree metadata for explicitly authorized repositories; separate from
local byte inventory (streaming_inventory.py). Hosted Python standard-library
adapter, not a freestanding engine.

## Run

Use a pre-existing read-only credential with access to the requested repositories.
Set GITHUB_TOKEN through the caller's existing protected environment; never put
the credential in a command line, file committed to Git, or public workflow log.

```sh
python3 scripts/federation/github_tree_inventory.py --self-test
python3 scripts/federation/github_tree_inventory.py \
  --repo OWNER/REPO --repo OWNER/OTHER@master \
  --output "$HOME/private-inventory-new"
```

Alternatively use --owner OWNER for accessible owned/organization repositories.
The output directory must not already exist. Do not upload private inventory
output to a public repo or CI artifact.

Each repository gets a numbered JSONL file; each row identifies a commit,
root tree, path, parent, type, mode, Git object ID, byte size when known,
extension, symlink and submodule markers. receipt.json records each repository,
counts, logical bytes, extensions, JSONL SHA-256 and completeness state.
Partial failures retain a .partial.jsonl file and return nonzero. A truncated
recursive tree is discarded and traversed using exact nonrecursive trees.
Missing parent directories, duplicate paths and unknown blob sizes block.

## Evidence boundary

Git tree metadata is not raw-file content verification, semantic interpretation,
authorship, history, Git LFS object bytes, untracked local files, Drive data,
or archive-member inventory. A symlink or submodule entry is not followed.
Owner discovery is bounded by the visibility of the credential, not proof of
every repository that exists. The local streaming scanner remains separate.

The offline self-test covers invalid scopes, recursive fallback, truncated
nonrecursive failure, partial failures, receipt hash and no overwrite.
The existing federation test discovery also runs the embedded test cases.

Rollback: retain the isolated feature branch and its evidence; do not merge
or enable any automation without review. No changes to credentials, rulesets,
existing source modules, or private output destinations. claim_allowed=false.

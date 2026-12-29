#!/usr/bin/env python3
"""Private, read-only GitHub tree census; hosted Python stdlib adapter.

Run with an already authorized, read-only GITHUB_TOKEN:
  python3 scripts/federation/github_tree_inventory.py --repo OWNER/REPO \
    --repo OWNER/OTHER@main --output NEW_PRIVATE_DIRECTORY
  python3 scripts/federation/github_tree_inventory.py --owner OWNER \
    --output NEW_PRIVATE_DIRECTORY
  python3 scripts/federation/github_tree_inventory.py --self-test

Never upload the output to a public repository or public CI artifact.
Git object IDs are not raw-content SHA-256 or authorship proof.
For local byte hashing use the existing streaming_inventory.py.
"""
import argparse
import collections
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import unittest

NAME = re.compile(r"[A-Za-z0-9_.-]+")
OID = re.compile(r"[0-9a-f]{40}")
API = "https://api.github.com"
SCHEMA = "rafgittools.github-tree-inventory.v2"


class InventoryError(Exception):
    pass


def check_name(value):
    if not NAME.fullmatch(value) or value in (".", ".."):
        raise InventoryError("INVALID_NAME")
    return value


def split_spec(spec):
    repo, sep, ref = spec.partition("@")
    parts = repo.split("/")
    if len(parts) != 2:
        raise InventoryError("INVALID_REPOSITORY")
    for part in parts:
        check_name(part)
    if sep and not ref:
        raise InventoryError("EMPTY_REF")
    return repo, ref or None


def check_oid(value):
    if not isinstance(value, str) or not OID.fullmatch(value):
        raise InventoryError("INVALID_OBJECT_ID")
    return value


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class GitHub:
    def __init__(self, token):
        if not token:
            raise InventoryError("TOKEN_VAZIO_READ_CREDENTIAL")
        self.token = token
        self.opener = urllib.request.build_opener(NoRedirect())

    def get(self, endpoint):
        if not endpoint.startswith("/") or endpoint.startswith("//"):
            raise InventoryError("INVALID_ENDPOINT")
        request = urllib.request.Request(API + endpoint, headers={
            "Authorization": "Bearer " + self.token,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "RafGitTools-tree-inventory-v2",
        })
        try:
            with self.opener.open(request, timeout=60) as response:
                raw = response.read(64 * 1024 * 1024 + 1)
            if len(raw) > 64 * 1024 * 1024:
                raise InventoryError("RESPONSE_LIMIT")
            return json.loads(raw)
        except urllib.error.HTTPError as exc:
            raise InventoryError("HTTP_" + str(exc.code)) from None
        except (OSError, ValueError):
            raise InventoryError("TRANSPORT_OR_JSON_FAILURE") from None


def discover_owner(api, owner):
    check_name(owner)
    seen = set()
    for page in range(1, 10001):
        items = api.get("/user/repos?affiliation=owner,organization_member"
                        "&sort=full_name&direction=asc&per_page=100&page=" + str(page))
        if not isinstance(items, list):
            raise InventoryError("INVALID_REPOSITORY_PAGE")
        for item in items:
            name = item["full_name"]
            if name.split("/")[0].casefold() == owner.casefold():
                split_spec(name)
                if name.casefold() in seen:
                    raise InventoryError("REPEATED_REPOSITORY_PAGE")
                seen.add(name.casefold())
                yield name
        if len(items) < 100:
            return
    raise InventoryError("PAGINATION_LIMIT")


def read_tree(api, base, oid, recursive):
    check_oid(oid)
    obj = api.get(base + "/git/trees/" + oid + ("?recursive=1" if recursive else ""))
    if obj.get("sha") != oid or type(obj.get("truncated")) is not bool:
        raise InventoryError("TREE_IDENTITY_OR_TRUNCATION_UNKNOWN")
    if not isinstance(obj.get("tree"), list):
        raise InventoryError("INVALID_TREE")
    return obj


def tree_entries(api, base, oid):
    root = read_tree(api, base, oid, True)
    if not root["truncated"]:
        yield from root["tree"]
        return
    # Discard truncated results. Walk exact nonrecursive subtrees instead.
    stack = [("", oid)]
    while stack:
        prefix, current = stack.pop()
        obj = read_tree(api, base, current, False)
        if obj["truncated"]:
            raise InventoryError("NONRECURSIVE_TREE_TRUNCATED")
        for raw in obj["tree"]:
            item = dict(raw)
            if not isinstance(item.get("path"), str) or "/" in item["path"]:
                raise InventoryError("INVALID_NONRECURSIVE_PATH")
            item["path"] = prefix + item["path"]
            yield item
            if item.get("type") == "tree":
                stack.append((item["path"] + "/", check_oid(item["sha"])))


def scan(api, spec, emit):
    repo, ref = split_spec(spec)
    base = "/repos/" + repo
    meta = api.get(base)
    if meta["full_name"].casefold() != repo.casefold():
        raise InventoryError("REPOSITORY_IDENTITY_MISMATCH")
    ref = ref or meta["default_branch"]
    commit = api.get(base + "/commits/" + urllib.parse.quote(ref, safe=""))
    head = check_oid(commit["sha"])
    tree = check_oid(commit["commit"]["tree"]["sha"])
    seen = {}
    counts = collections.Counter()
    suffixes = collections.Counter()
    total = 0
    for item in tree_entries(api, base, tree):
        path, kind, mode = item["path"], item["type"], item["mode"]
        if (not isinstance(path, str) or any(p in ("", ".", "..") for p in path.split("/"))
                or "\x00" in path or path in seen):
            raise InventoryError("INVALID_OR_DUPLICATE_PATH")
        if (kind, mode) not in {("tree", "040000"), ("blob", "100644"),
                               ("blob", "100755"), ("blob", "120000"),
                               ("commit", "160000")}:
            raise InventoryError("UNSUPPORTED_TREE_ENTRY")
        oid = check_oid(item["sha"])
        size = item.get("size") if kind == "blob" else None
        if kind == "blob" and (type(size) is not int or size < 0):
            raise InventoryError("UNKNOWN_BLOB_SIZE")
        seen[path] = kind
        parent = path.rpartition("/")[0]
        suffix = Path(path).suffix.lower() if kind == "blob" else None
        counts[kind] += 1
        if kind == "blob":
            total += size
            suffixes[suffix or "(none)"] += 1
        emit({"repository": repo, "commit": head, "root_tree": tree,
              "path": path, "parent": parent, "type": kind, "mode": mode,
              "git_object_sha1": oid, "size_bytes": size, "suffix": suffix,
              "symlink": mode == "120000", "submodule": mode == "160000"})
    for path in seen:
        parent = path.rpartition("/")[0]
        if parent and seen.get(parent) != "tree":
            raise InventoryError("MISSING_PARENT_TREE")
    return {"repository": repo, "ref": ref, "commit": head, "root_tree": tree,
            "private": meta.get("private"), "files": counts["blob"],
            "directories": counts["tree"], "submodules": counts["commit"],
            "logical_blob_bytes": total, "extensions": dict(sorted(suffixes.items())),
            "status": "TREE_METADATA_COMPLETE", "content_sha256_verified": False}


def run(api, specs, output):
    # Never overwrite any previous inventory. Local output only.
    output.mkdir(mode=0o700, parents=False, exist_ok=False)
    summaries = []
    for i, spec in enumerate(specs):
        part = output / ("%06d.partial.jsonl" % i)
        final = output / ("%06d.jsonl" % i)
        digest = hashlib.sha256()
        try:
            with part.open("xb") as stream:
                def emit(record):
                    line = (json.dumps(record, ensure_ascii=True, sort_keys=True,
                                       separators=(",", ":")) + "\n").encode("ascii")
                    stream.write(line)
                    digest.update(line)
                summary = scan(api, spec, emit)
                stream.flush()
                os.fsync(stream.fileno())
            part.rename(final)
            summary.update({"index_file": final.name, "index_sha256": digest.hexdigest()})
        except (InventoryError, KeyError, TypeError, ValueError, OSError) as exc:
            summary = {"requested": spec, "status": "BLOCKED_PARTIAL",
                       "reason": str(exc) if isinstance(exc, InventoryError) else type(exc).__name__,
                       "partial_file": part.name if part.exists() else None}
        summaries.append(summary)
    complete = sum(s["status"] == "TREE_METADATA_COMPLETE" for s in summaries)
    report = {"schema": SCHEMA, "requested": len(specs), "complete": complete,
              "blocked": len(specs) - complete, "repositories": summaries,
              "claim_allowed": False, "payload_copied": False,
              "scope": "PINNED_GIT_TREE_METADATA_ONLY"}
    with (output / "receipt.json").open("x", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=True, indent=2, sort_keys=True)
        handle.write("\n")
    return 0 if complete == len(specs) and specs else 2


class Tests(unittest.TestCase):
    def test_paths(self):
        self.assertEqual(split_spec("a/b@feature/x"), ("a/b", "feature/x"))
        for bad in ("../b", "a/..", "a/b@", "a/b/c"):
            with self.assertRaises(InventoryError):
                split_spec(bad)

    def test_truncated_fallback(self):
        a, b, c = "a"*40, "b"*40, "c"*40
        class Fake:
            def get(self, endpoint):
                if endpoint.endswith("?recursive=1"):
                    return {"sha": a, "truncated": True, "tree": [{"path": "discard"}]}
                if endpoint.endswith(a):
                    return {"sha": a, "truncated": False, "tree": [
                        {"path": "dir", "type": "tree", "sha": b, "mode": "040000"}]}
                return {"sha": b, "truncated": False, "tree": [
                    {"path": "file.c", "type": "blob", "sha": c, "mode": "100644", "size": 3}]}
        self.assertEqual([x["path"] for x in tree_entries(Fake(), "/repos/a/b", a)],
                         ["dir", "dir/file.c"])

    def test_truncated_leaf_fails(self):
        class Fake:
            def get(self, endpoint):
                return {"sha": "a"*40, "truncated": True, "tree": []}
        with self.assertRaises(InventoryError):
            list(tree_entries(Fake(), "/repos/a/b", "a"*40))

    def test_receipt_and_partial(self):
        import tempfile
        a, b, c = "a"*40, "b"*40, "c"*40
        class Fake:
            def get(self, endpoint):
                if "/bad/" in endpoint or endpoint.endswith("/bad"):
                    raise InventoryError("HTTP_403")
                if "/commits/" in endpoint:
                    return {"sha": a, "commit": {"tree": {"sha": b}}}
                if "/git/trees/" in endpoint:
                    return {"sha": b, "truncated": False, "tree": [
                        {"path": "a.c", "type": "blob", "mode": "100644", "sha": c, "size": 3}]}
                return {"full_name": "a/good", "default_branch": "main", "private": True}
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "new"
            self.assertEqual(run(Fake(), ["a/good", "a/bad"], out), 2)
            receipt = json.loads((out / "receipt.json").read_text())
            self.assertEqual(receipt["complete"], 1)
            self.assertEqual(receipt["blocked"], 1)
            first = receipt["repositories"][0]
            self.assertEqual(first["logical_blob_bytes"], 3)
            self.assertEqual(first["index_sha256"],
                             hashlib.sha256((out / first["index_file"]).read_bytes()).hexdigest())
            self.assertFalse(receipt["claim_allowed"])
            with self.assertRaises(FileExistsError):
                run(Fake(), ["a/good"], out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", action="append", default=[])
    parser.add_argument("--owner", action="append", default=[])
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return 0 if unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful() else 1
    if not args.output or not (args.repo or args.owner):
        parser.error("provide --output and explicit --repo or --owner")
    os.umask(0o077)
    try:
        api = GitHub(os.environ.get("GITHUB_TOKEN"))
        specs = list(args.repo)
        for owner in args.owner:
            specs.extend(discover_owner(api, owner))
        for spec in specs:
            split_spec(spec)
        specs = sorted(set(specs))
        if not specs:
            raise InventoryError("EMPTY_AUTHORIZED_SCOPE")
        return run(api, specs, args.output)
    except (InventoryError, OSError, KeyError, TypeError, ValueError) as exc:
        print("BLOCKED: " + (str(exc) if isinstance(exc, InventoryError)
                             else type(exc).__name__), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

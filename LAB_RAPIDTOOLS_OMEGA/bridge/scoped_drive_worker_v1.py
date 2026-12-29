#!/usr/bin/env python3
"""Scoped Drive metadata worker. Hosted Python stdlib; no shell or write API.
Private config, queue, credentials and results must live outside a Git checkout.
"""
import argparse
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import sqlite3
import time
import unicodedata
import urllib.parse
import urllib.request
from uuid import UUID

OPS = {"LIST", "TREE", "FIND_NAME", "INDEX_LEXICAL_NAME"}
SCHEMA = "rafaelia.scoped-drive-plan.v1"
MAX_INPUT = 16384
MAX_RESPONSE = 2 * 1024 * 1024
FOLDER = "application/vnd.google-apps.folder"

def require(ok, code):
    if not ok:
        raise ValueError(code)

def canonical(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")

def digest(x):
    return hashlib.sha256(canonical(x)).hexdigest()

def unique(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, "DUPLICATE_KEY")
        result[k] = v
    return result

def parse(raw):
    require(len(raw) <= MAX_INPUT, "INPUT_LIMIT")
    return json.loads(raw, object_pairs_hook=unique, parse_constant=lambda _: require(False, "NONFINITE"))

def read(path):
    with Path(path).open("rb") as f:
        return parse(f.read(MAX_INPUT + 1))

def exact(obj, keys):
    require(type(obj) is dict and set(obj) == set(keys.split()), "FIELDS")

def validate(plan):
    exact(plan, "schema request_id root_alias operations query depth max_items expires_at claim_allowed")
    require(plan["schema"] == SCHEMA and plan["claim_allowed"] is False, "SCHEMA_OR_CLAIM")
    u = UUID(plan["request_id"])
    require(u.version == 4 and str(u) == plan["request_id"], "ID")
    require(isinstance(plan["root_alias"], str) and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", plan["root_alias"]), "ROOT_ALIAS")
    ops = plan["operations"]
    require(type(ops) is list and 1 <= len(ops) <= len(OPS) and all(type(x) is str and x in OPS for x in ops), "OPERATIONS")
    require(ops == sorted(set(ops)), "ORDER_OR_DUPLICATE")
    q = plan["query"]
    require(type(q) is str and len(q.encode("utf-8")) <= 256 and not any(ord(x) < 32 for x in q), "QUERY")
    require(("FIND_NAME" in ops) == bool(q.strip()), "QUERY_SCOPE")
    require(type(plan["depth"]) is int and 1 <= plan["depth"] <= 8, "DEPTH")
    require(type(plan["max_items"]) is int and 1 <= plan["max_items"] <= 5000, "BUDGET")
    require(type(plan["expires_at"]) is int, "EXPIRY")
    return plan

def binding(plan, config):
    validate(plan)
    exact(config, "roots")
    roots = config["roots"]
    require(type(roots) is dict and plan["root_alias"] in roots, "UNKNOWN_ROOT")
    root = roots[plan["root_alias"]]
    require(type(root) is str and re.fullmatch(r"[A-Za-z0-9_-]{1,256}", root), "ROOT_ID")
    return {"plan_sha256": digest(plan), "root_binding_sha256": digest([plan["root_alias"], root])}

def check_time(plan, now):
    require(now < plan["expires_at"] <= now + 86400, "EXPIRED_OR_TOO_LONG")

def key():
    raw = bytes.fromhex(os.environ.get("RAF_BROKER_HMAC_HEX", ""))
    require(len(raw) >= 32, "BROKER_KEY_REQUIRED")
    return raw

def sign(binding_data, secret):
    return hmac.new(secret, canonical(binding_data), hashlib.sha256).hexdigest()

def approve(plan, config, secret, confirmed_digest, now):
    check_time(validate(plan), now)
    b = binding(plan, config)
    require(hmac.compare_digest(b["plan_sha256"], confirmed_digest), "CONFIRM_EXACT_PLAN")
    return {"schema": "rafaelia.scoped-drive-approval.v1", **b, "mac": sign(b, secret)}

def verify(plan, config, approval, secret, now):
    check_time(validate(plan), now)
    exact(approval, "schema plan_sha256 root_binding_sha256 mac")
    b = binding(plan, config)
    require(approval["schema"] == "rafaelia.scoped-drive-approval.v1", "APPROVAL_SCHEMA")
    require(all(approval[k] == v for k, v in b.items()), "APPROVAL_BINDING")
    require(type(approval["mac"]) is str and hmac.compare_digest(approval["mac"], sign(b, secret)), "APPROVAL_MAC")
    return b

def norm(s):
    return unicodedata.normalize("NFKC", s).casefold()

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

class DriveRead:
    def __init__(self, token):
        require(bool(token) and "\n" not in token and "\r" not in token, "DRIVE_TOKEN_REQUIRED")
        self.token = token
        self.opener = urllib.request.build_opener(NoRedirect())
    def page(self, folder, cursor):
        require(re.fullmatch(r"[A-Za-z0-9_-]{1,256}", folder), "FOLDER_ID")
        params = {"q": "'" + folder + "' in parents and trashed = false",
                  "fields": "nextPageToken,incompleteSearch,files(id,name,mimeType,parents,size,modifiedTime)",
                  "pageSize": 100, "supportsAllDrives": "true", "includeItemsFromAllDrives": "true"}
        if cursor is not None:
            params["pageToken"] = cursor
        url = "https://www.googleapis.com/drive/v3/files?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={"Authorization": "Bearer " + self.token, "Cache-Control": "no-store"})
        with self.opener.open(req, timeout=30) as response:
            raw = response.read(MAX_RESPONSE + 1)
        require(len(raw) <= MAX_RESPONSE, "RESPONSE_LIMIT")
        return json.loads(raw, object_pairs_hook=unique)

def scan(plan, root, provider):
    """Only lists descendants of trusted root; never follows Drive shortcuts."""
    rows, queue, visited, seen = [], [(root, 1)], set(), set()
    pages = 0
    deadline = time.monotonic() + 120
    depth = 1 if plan["operations"] == ["LIST"] else plan["depth"]
    while queue:
        folder, level = queue.pop(0)
        require(folder not in visited, "FOLDER_CYCLE")
        visited.add(folder)
        cursor, cursors = None, set()
        while True:
            require(int(time.time()) < plan["expires_at"], "EXPIRED_BEFORE_PAGE")
            require(time.monotonic() < deadline, "RUN_TIME_BUDGET")
            pages += 1
            require(pages <= 500, "PAGE_BUDGET")
            page = provider.page(folder, cursor)
            require(int(time.time()) < plan["expires_at"], "EXPIRED_AFTER_PAGE")
            require(time.monotonic() < deadline, "RUN_TIME_BUDGET")
            require(type(page) is dict and page.get("incompleteSearch") is not True and type(page.get("files")) is list, "INCOMPLETE_OR_BAD_PAGE")
            for item in page["files"]:
                require(type(item) is dict and folder in item.get("parents", []), "PARENT_MISMATCH")
                ident, name, mime = item["id"], item["name"], item["mimeType"]
                require(type(ident) is str and re.fullmatch(r"[A-Za-z0-9_-]{1,256}", ident) and ident not in seen, "IDENTITY")
                require(type(name) is str and 0 < len(name.encode("utf-8")) <= 4096 and type(mime) is str, "NAME_OR_MIME")
                seen.add(ident)
                require(len(rows) < plan["max_items"], "ITEM_BUDGET")
                rows.append({"id": ident, "parent": folder, "name": name, "mime": mime, "depth": level,
                             "size": item.get("size"), "modified_time": item.get("modifiedTime")})
                if mime == FOLDER and level < depth:
                    queue.append((ident, level + 1))
            cursor = page.get("nextPageToken")
            if cursor is None:
                break
            require(type(cursor) is str and 0 < len(cursor) <= 4096 and cursor not in cursors, "CURSOR")
            cursors.add(cursor)
    outputs = {}
    for op in plan["operations"]:
        if op == "LIST":
            outputs[op] = [r for r in rows if r["depth"] == 1]
        elif op == "TREE":
            outputs[op] = rows
        elif op == "FIND_NAME":
            outputs[op] = [r for r in rows if norm(plan["query"]) in norm(r["name"])]
        elif op == "INDEX_LEXICAL_NAME":
            index = {}
            for r in rows:
                for term in sorted(set(re.findall(r"[^\W_]+", norm(r["name"])))):
                    index.setdefault(term, []).append(r["id"])
            outputs[op] = index
    return {"schema": "rafaelia.scoped-drive-result.v1", "plan_sha256": digest(plan),
            "scope": "METADATA_NAMES_ONLY_DEPTH_BOUNDED_NONATOMIC", "pages": pages,
            "observed_items": len(rows), "outputs": outputs, "claim_allowed": False}

def private_dir(path):
    p = Path(path).resolve(strict=True)
    require(p.is_dir() and not any((x / ".git").exists() for x in [p, *p.parents]), "PRIVATE_DIR_OUTSIDE_GIT")
    require(p.stat().st_mode & 0o077 == 0, "PRIVATE_DIR_MODE_0700")
    return p

def write_new(path, data):
    raw = canonical(data)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    require(Path(path).read_bytes() == raw, "READBACK")
    return hashlib.sha256(raw).hexdigest()

def run(plan, config, approval, secret, provider, directory, now):
    bound = verify(plan, config, approval, secret, now)
    directory = private_dir(directory)
    ident = plan["request_id"]
    db = sqlite3.connect(directory / "queue.sqlite3", timeout=10)
    try:
        db.execute("CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, plan_hash TEXT NOT NULL UNIQUE, state TEXT NOT NULL)")
        with db:
            db.execute("INSERT INTO jobs VALUES (?, ?, 'CLAIMED')", (ident, bound["plan_sha256"]))
        # No automatic retry after claim, including after crash or partial write.
        try:
            result = scan(plan, config["roots"][plan["root_alias"]], provider)
            require(int(time.time()) < plan["expires_at"], "EXPIRED_DURING_RUN")
            sha = write_new(directory / (ident + ".result.json"), result)
            receipt = {"schema": "rafaelia.scoped-drive-receipt.v1", "request_id": ident, **bound,
                       "result_sha256": sha, "state": "LOCAL_READBACK_ONLY", "drive_receipt": "TOKEN_VAZIO",
                       "supabase_receipt": "TOKEN_VAZIO", "github_delivery": "NOT_REQUESTED", "claim_allowed": False}
            write_new(directory / (ident + ".receipt.json"), receipt)
            with db:
                db.execute("UPDATE jobs SET state='LOCAL_READBACK_ONLY' WHERE id=? AND state='CLAIMED'", (ident,))
            return receipt
        except Exception:
            with db:
                db.execute("UPDATE jobs SET state='BLOCKED_RECONCILE' WHERE id=? AND state='CLAIMED'", (ident,))
            raise
    finally:
        db.close()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["inspect", "approve", "run"])
    ap.add_argument("plan")
    ap.add_argument("config")
    ap.add_argument("--private-dir", required=True)
    ap.add_argument("--approval")
    ap.add_argument("--confirm-digest")
    a = ap.parse_args()
    try:
        directory = private_dir(a.private_dir)
        plan, config = read(a.plan), read(a.config)
        b = binding(plan, config)
        now = int(time.time())
        check_time(plan, now)
        if a.action == "inspect":
            # Private terminal only; do not run with public CI logging.
            print(canonical({"plan": plan, **b}).decode())
        elif a.action == "approve":
            require(bool(a.confirm_digest), "CONFIRM_REQUIRED")
            approval = approve(plan, config, key(), a.confirm_digest, now)
            write_new(directory / (plan["request_id"] + ".approval.json"), approval)
            print("APPROVAL_WRITTEN")
        else:
            require(bool(a.approval), "APPROVAL_REQUIRED")
            run(plan, config, read(a.approval), key(), DriveRead(os.environ.get("RAF_DRIVE_READ_TOKEN", "")), directory, now)
            print("LOCAL_READBACK_ONLY")
    except Exception:
        # Never echo provider errors, filenames, token, body or cursor in logs.
        print("BLOCKED_OR_RECONCILE")
        return 3
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Private local materialization of an exact informational tree plan.

No Drive API, payload copy, deletion, symlink traversal or automatic retry.
Run with python -m LAB_RAPIDTOOLS_OMEGA.bridge.informational_tree_local_apply_v1.
"""
from __future__ import annotations

import argparse
import hmac
import json
import os
import stat
import time
from pathlib import Path

from .informational_tree_plan_v1 import compile_plan, read_source, require
from .scoped_drive_worker_v1 import canonical, digest, private_dir, sign

SCHEMA = "rafaelia.informational-tree-local-approval.v1"
MAX_ITEMS = 100
MAX_DIRS = 1000
FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


def exact_plan(source, plan):
    require(type(plan) is dict, "PLAN_TYPE")
    expected = compile_plan(source, plan.get("destination_alias"))
    require(hmac.compare_digest(canonical(expected), canonical(plan)), "PLAN_MISMATCH")
    require(expected["observed_items"] <= MAX_ITEMS, "APPLY_ITEM_LIMIT")
    paths = {("TREE",)}
    for entry in expected["entries"]:
        for path in entry["planned_directories"]:
            parts = tuple(path.split("/"))
            require(parts[0] == "TREE" and all(
                p and p not in (".", "..") and len(p.encode("utf-8")) <= 255
                and chr(92) not in p and chr(0) not in p for p in parts), "PATH_SEGMENT")
            for end in range(1, len(parts) + 1):
                paths.add(parts[:end])
    require(len(paths) <= MAX_DIRS, "APPLY_DIR_LIMIT")
    return sorted(paths, key=lambda x: (len(x), x))


def binding(source, plan, root, fd, expires_at):
    exact_plan(source, plan)
    st = os.fstat(fd)
    require(stat.S_ISDIR(st.st_mode) and st.st_uid == os.geteuid()
            and st.st_mode & 0o077 == 0, "ROOT_PERMISSIONS")
    require(type(expires_at) is int, "EXPIRY_TYPE")
    return {"schema": SCHEMA, "plan_sha256": digest(plan),
            "source_sha256": digest(source),
            "root_sha256": digest([str(root), st.st_dev, st.st_ino,
                                    plan["destination_alias"]]),
            "expires_at": expires_at, "claim_allowed": False}


def check_time(expires_at):
    require(type(expires_at) is int, "EXPIRY_TYPE")
    now = int(time.time())
    require(now < expires_at <= now + 3600, "EXPIRED_OR_TOO_LONG")


def secret_check(secret):
    require(type(secret) is bytes and len(secret) >= 32, "APPLY_KEY_REQUIRED")


def approve(source, plan, root, secret, confirmed_digest, expires_at):
    secret_check(secret)
    check_time(expires_at)
    root = private_dir(root)
    fd = os.open(root, FLAGS)
    try:
        data = binding(source, plan, root, fd, expires_at)
        require(type(confirmed_digest) is str and hmac.compare_digest(
            data["plan_sha256"], confirmed_digest), "CONFIRM_EXACT_PLAN")
        return {**data, "mac": sign(data, secret)}
    finally:
        os.close(fd)


def open_chain(fd, parts):
    current = os.dup(fd)
    try:
        for part in parts:
            nxt = os.open(part, FLAGS, dir_fd=current)
            os.close(current)
            current = nxt
        return current
    except BaseException:
        os.close(current)
        raise


def write_receipt(fd, receipt):
    raw = canonical(receipt)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    with os.fdopen(os.open("receipt.json", flags, 0o600, dir_fd=fd), "wb") as out:
        out.write(raw)
        out.flush()
        os.fsync(out.fileno())
    with os.fdopen(os.open("receipt.json", os.O_RDONLY | os.O_NOFOLLOW,
                          dir_fd=fd), "rb") as inp:
        require(inp.read(len(raw) + 1) == raw, "RECEIPT_READBACK")
    os.fsync(fd)


def apply_local(source, plan, root, approval, secret):
    secret_check(secret)
    paths = exact_plan(source, plan)
    require(type(approval) is dict and "expires_at" in approval, "APPROVAL_TYPE")
    check_time(approval["expires_at"])
    root = private_dir(root)
    rootfd = os.open(root, FLAGS)
    try:
        data = binding(source, plan, root, rootfd, approval["expires_at"])
        require(set(approval) == set(data) | {"mac"} and
                all(approval[k] == v for k, v in data.items()), "APPROVAL_BINDING")
        require(type(approval["mac"]) is str and hmac.compare_digest(
            approval["mac"], sign(data, secret)), "APPROVAL_MAC")
        check_time(data["expires_at"])
        job = "TREE_APPLY__" + data["plan_sha256"]
        # Exclusive claim: failures leave this directory for explicit reconciliation.
        os.mkdir(job, 0o700, dir_fd=rootfd)
        os.fsync(rootfd)
        jobfd = os.open(job, FLAGS, dir_fd=rootfd)
        try:
            for parts in paths:
                check_time(data["expires_at"])
                parentfd = open_chain(jobfd, parts[:-1])
                try:
                    os.mkdir(parts[-1], 0o700, dir_fd=parentfd)
                    os.fsync(parentfd)
                finally:
                    os.close(parentfd)
            expected = {}
            for parts in paths:
                expected.setdefault(parts[:-1], set()).add(parts[-1])
                expected.setdefault(parts, set())
            for parts, children in expected.items():
                check_time(data["expires_at"])
                fd = open_chain(jobfd, parts)
                try:
                    require(set(os.listdir(fd)) == children, "TREE_READBACK")
                finally:
                    os.close(fd)
            receipt = {"schema": "rafaelia.informational-tree-local-receipt.v1",
                       **{k: data[k] for k in ("plan_sha256", "source_sha256", "root_sha256")},
                       "state": "LOCAL_TREE_READBACK_ONLY", "job": job,
                       "directories_created": len(paths) + 1,
                       "tree_directories": len(paths), "files_created": 1,
                       "drive_writes": 0, "payloads_copied": 0,
                       "claim_allowed": False}
            check_time(data["expires_at"])
            write_receipt(jobfd, receipt)
            return receipt
        finally:
            os.close(jobfd)
    finally:
        os.close(rootfd)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("inspect", "approve", "apply"))
    parser.add_argument("source", type=Path)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--private-root", type=Path, required=True)
    parser.add_argument("--approval", type=Path)
    parser.add_argument("--confirm-digest")
    parser.add_argument("--expires-at", type=int)
    args = parser.parse_args()
    try:
        source, plan = read_source(args.source), read_source(args.plan)
        paths = exact_plan(source, plan)
        if args.action == "inspect":
            print(json.dumps({"plan_sha256": digest(plan),
                              "source_sha256": digest(source),
                              "tree_directories": len(paths),
                              "claim_allowed": False}))
        else:
            secret = bytes.fromhex(os.environ.get("RAF_TREE_APPLY_HMAC_HEX", ""))
            if args.action == "approve":
                approval = approve(source, plan, args.private_root, secret,
                                   args.confirm_digest, args.expires_at)
                # Private stdout only; caller owns confidential approval storage.
                print(canonical(approval).decode("utf-8"))
            else:
                require(args.approval is not None, "APPROVAL_REQUIRED")
                receipt = apply_local(source, plan, args.private_root,
                                      read_source(args.approval), secret)
                print(receipt["state"])
    except Exception:
        print("BLOCKED_OR_RECONCILE")
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Compile bounded Drive metadata into a directory plan without creating it.

The input is a ``rafaelia.scoped-drive-result.v1`` result produced by
``scoped_drive_worker_v1.py``.  This module is deliberately PLAN_ONLY: it does
not call Drive, create directories, copy payloads or follow shortcuts.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote


SCHEMA = "rafaelia.informational-tree-plan.v1"
SOURCE_SCHEMA = "rafaelia.scoped-drive-result.v1"
FOLDER_MIME = "application/vnd.google-apps.folder"
MAX_ITEMS = 5000
MAX_SOURCE_BYTES = 32 * 1024 * 1024
MAX_SEGMENT_BYTES = 255
ID_PATTERN = re.compile(r"[A-Za-z0-9_-]{1,256}")
SOURCE_SCOPE = "METADATA_NAMES_ONLY_DEPTH_BOUNDED_NONATOMIC"


def require(condition: bool, code: str) -> None:
    if not condition:
        raise ValueError(code)


def safe_segment(value: str) -> str:
    """Return a reversible, Android/filesystem-neutral path segment."""
    require(isinstance(value, str) and value != "", "EMPTY_SEGMENT")
    # Escape underscores explicitly: urllib.quote always preserves them.
    return quote(value, safe="-_.()[]{}", encoding="utf-8", errors="strict").replace("_", "%5F")


def bounded_segment(value: str) -> str:
    """Keep a portable component; long originals remain in the plan metadata."""
    if len(value.encode("ascii")) <= MAX_SEGMENT_BYTES:
        return value
    return "__SHA256__" + hashlib.sha256(value.encode("ascii")).hexdigest()


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "DUPLICATE_KEY")
        result[key] = value
    return result


def read_source(path: Path) -> dict:
    with path.open("rb") as stream:
        raw = stream.read(MAX_SOURCE_BYTES + 1)
    require(len(raw) <= MAX_SOURCE_BYTES, "SOURCE_BYTE_LIMIT")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs,
                      parse_constant=lambda _: require(False, "NONFINITE"))


def typed(value, reason: str):
    return {"value": value, "reason": None if value is not None else reason}


def validate_source(source: dict) -> list[dict]:
    require(isinstance(source, dict), "SOURCE_TYPE")
    require(source.get("schema") == SOURCE_SCHEMA, "SOURCE_SCHEMA")
    require(source.get("claim_allowed") is False, "SOURCE_CLAIM")
    outputs = source.get("outputs")
    require(isinstance(outputs, dict) and isinstance(outputs.get("TREE"), list), "TREE_REQUIRED")
    require(source.get("scope") == SOURCE_SCOPE, "SOURCE_SCOPE")
    source_hash = source.get("plan_sha256")
    require(type(source_hash) is str and re.fullmatch(r"[0-9a-f]{64}", source_hash) is not None, "SOURCE_PLAN_HASH")
    rows = outputs["TREE"]
    require(len(rows) <= MAX_ITEMS, "ITEM_LIMIT")
    if "observed_items" in source:
        require(type(source["observed_items"]) is int and source["observed_items"] == len(rows), "ITEM_COUNT")
    seen = set()
    by_id = {}
    for row in rows:
        require(isinstance(row, dict), "ROW_TYPE")
        require(set(row) == {"id", "parent", "name", "mime", "depth", "size", "modified_time"}, "ROW_FIELDS")
        require(type(row["id"]) is str and ID_PATTERN.fullmatch(row["id"]) and row["id"] not in seen, "ROW_ID")
        require(type(row["parent"]) is str and ID_PATTERN.fullmatch(row["parent"]) and row["parent"] != row["id"], "ROW_PARENT")
        require(type(row["name"]) is str and 0 < len(row["name"].encode("utf-8")) <= 4096, "ROW_NAME")
        require(type(row["mime"]) is str and 0 < len(row["mime"].encode("utf-8")) <= 4096 and type(row["depth"]) is int and 1 <= row["depth"] <= 8, "ROW_CLASS")
        require(row["size"] is None or (type(row["size"]) is str and re.fullmatch(r"[0-9]{1,32}", row["size"])), "ROW_SIZE")
        require(row["modified_time"] is None or (type(row["modified_time"]) is str and 0 < len(row["modified_time"]) <= 128), "ROW_MODIFIED_TIME")
        seen.add(row["id"])
        by_id[row["id"]] = row
    roots = set()
    for row in rows:
        parent = by_id.get(row["parent"])
        if row["depth"] == 1:
            require(parent is None, "ROOT_IN_TREE")
            roots.add(row["parent"])
        else:
            require(parent is not None and parent["mime"] == FOLDER_MIME and parent["depth"] == row["depth"] - 1, "PARENT_DEPTH_OR_KIND")
    require(len(roots) <= 1, "MULTIPLE_ROOTS")
    return rows


def compile_plan(source: dict, destination_alias: str) -> dict:
    rows = validate_source(source)
    require(type(destination_alias) is str and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", destination_alias), "DESTINATION_ALIAS")

    by_parent = defaultdict(list)
    mime_counts = Counter()
    gap_counts = Counter()
    entries = []
    expansions = set()

    for row in rows:
        by_parent[row["parent"]].append(row["id"])
        mime_counts[row["mime"]] += 1
        if row["size"] is None:
            gap_counts["SIZE_NOT_OBSERVED"] += 1
        if row["modified_time"] is None:
            gap_counts["MODIFIED_TIME_NOT_OBSERVED"] += 1

        name = safe_segment(row["name"])
        ident = safe_segment(row["id"])
        mime = safe_segment(row["mime"])
        kind = "FOLDER" if row["mime"] == FOLDER_MIME else "FILE"
        expansion = "TREE/" + bounded_segment(f"{name}__ID__{ident}")
        require(expansion not in expansions, "EXPANSION_COLLISION")
        expansions.add(expansion)
        entries.append({
            "node_id": row["id"],
            "source_parent_id": row["parent"],
            "display_name": row["name"],
            "source_mime": row["mime"],
            "node_kind": kind,
            "depth": row["depth"],
            "expansion_directory": expansion,
            "planned_directories": [
                expansion,
                f"{expansion}/TYPE__{kind}",
                f"{expansion}/{bounded_segment('MIME__' + mime)}",
                f"{expansion}/SOURCE__GOOGLE_DRIVE",
                f"{expansion}/{bounded_segment('IDENTITY__' + ident)}",
                f"{expansion}/RELATIONS/{bounded_segment('PARENT__' + safe_segment(row['parent']))}",
                f"{expansion}/CARRY/NEXT_SELECTORS",
            ],
            "observed": {
                "size": typed(row["size"], "SIZE_NOT_OBSERVED"),
                "modified_time": typed(row["modified_time"], "MODIFIED_TIME_NOT_OBSERVED"),
            },
            "content_read": False,
            "payload_copied": False,
            "claim_allowed": False,
        })

    feedback = []
    for parent in sorted(by_parent):
        children = sorted(by_parent[parent])
        feedback.append({
            "target_parent_id": parent,
            "event": "CHILDREN_OBSERVED",
            "child_count": len(children),
            "child_ids": children,
            "propagation": "CHILD_TO_PARENT_DELTA_ONLY",
        })

    return {
        "schema": SCHEMA,
        "mode": "PLAN_ONLY",
        "destination_alias": destination_alias,
        "source_plan_sha256": source.get("plan_sha256", "TOKEN_VAZIO(SOURCE_PLAN_HASH_NOT_OBSERVED)"),
        "source_scope": source.get("scope", "TOKEN_VAZIO(SOURCE_SCOPE_NOT_OBSERVED)"),
        "observed_items": len(rows),
        "entries": entries,
        "reverse_feedback": feedback,
        "aggregates": {
            "mime_counts": dict(sorted(mime_counts.items())),
            "typed_gap_counts": dict(sorted(gap_counts.items())),
        },
        "execution": {
            "directories_created": 0,
            "files_created": 0,
            "drive_writes": 0,
            "payloads_copied": 0,
        },
        "next_action": "REVIEW_EXACT_PLAN_BEFORE_APPLY",
        "claim_allowed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--destination-alias", required=True)
    args = parser.parse_args()
    source = read_source(args.source)
    print(json.dumps(compile_plan(source, args.destination_alias), ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

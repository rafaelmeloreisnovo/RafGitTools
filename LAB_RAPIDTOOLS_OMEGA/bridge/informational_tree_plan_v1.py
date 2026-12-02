#!/usr/bin/env python3
"""Compile bounded Drive metadata into a directory plan without creating it.

The input is a ``rafaelia.scoped-drive-result.v1`` result produced by
``scoped_drive_worker_v1.py``.  This module is deliberately PLAN_ONLY: it does
not call Drive, create directories, copy payloads or follow shortcuts.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote


SCHEMA = "rafaelia.informational-tree-plan.v1"
SOURCE_SCHEMA = "rafaelia.scoped-drive-result.v1"
FOLDER_MIME = "application/vnd.google-apps.folder"


def require(condition: bool, code: str) -> None:
    if not condition:
        raise ValueError(code)


def safe_segment(value: str) -> str:
    """Return a reversible, Android/filesystem-neutral path segment."""
    require(isinstance(value, str) and value != "", "EMPTY_SEGMENT")
    return quote(value, safe="-_.()[]{}", encoding="utf-8", errors="strict")


def typed(value, reason: str):
    return {"value": value, "reason": None if value is not None else reason}


def validate_source(source: dict) -> list[dict]:
    require(isinstance(source, dict), "SOURCE_TYPE")
    require(source.get("schema") == SOURCE_SCHEMA, "SOURCE_SCHEMA")
    require(source.get("claim_allowed") is False, "SOURCE_CLAIM")
    outputs = source.get("outputs")
    require(isinstance(outputs, dict) and isinstance(outputs.get("TREE"), list), "TREE_REQUIRED")
    rows = outputs["TREE"]
    seen = set()
    for row in rows:
        require(isinstance(row, dict), "ROW_TYPE")
        require(set(row) == {"id", "parent", "name", "mime", "depth", "size", "modified_time"}, "ROW_FIELDS")
        require(isinstance(row["id"], str) and row["id"] not in seen, "ROW_ID")
        require(isinstance(row["parent"], str) and isinstance(row["name"], str), "ROW_IDENTITY")
        require(isinstance(row["mime"], str) and isinstance(row["depth"], int), "ROW_CLASS")
        seen.add(row["id"])
    return rows


def compile_plan(source: dict, destination_alias: str) -> dict:
    rows = validate_source(source)
    require(isinstance(destination_alias, str) and destination_alias, "DESTINATION_ALIAS")

    by_parent = defaultdict(list)
    mime_counts = Counter()
    gap_counts = Counter()
    entries = []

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
        expansion = f"TREE/{name}__ID__{ident}"
        entries.append({
            "node_id": row["id"],
            "source_parent_id": row["parent"],
            "display_name": row["name"],
            "node_kind": kind,
            "depth": row["depth"],
            "expansion_directory": expansion,
            "planned_directories": [
                expansion,
                f"{expansion}/TYPE__{kind}",
                f"{expansion}/MIME__{mime}",
                f"{expansion}/SOURCE__GOOGLE_DRIVE",
                f"{expansion}/IDENTITY__{ident}",
                f"{expansion}/RELATIONS/PARENT__{safe_segment(row['parent'])}",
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
    source = json.loads(args.source.read_text(encoding="utf-8"))
    print(json.dumps(compile_plan(source, args.destination_alias), ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

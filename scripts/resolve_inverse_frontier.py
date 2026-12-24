#!/usr/bin/env python3
"""Hosted, read-only reference adapter. No network, no implicit apply."""
import argparse
import hashlib
import json
import re
from pathlib import Path

SCHEMA = 'RAFAELIA_INVERSE_FRONTIER_USE_GROUPS_V1'
MAX_BYTES = 262144
CODE = re.compile(r'[A-Z][A-Z0-9_]{0,63}\Z')
SELECTOR = re.compile(r'(?:0[1-9]|1[0-2])_[A-Z0-9_]{1,48}\Z')
GROUP = re.compile(r'G(?:0[1-9]|1[0-2])_[A-Z0-9_]{1,48}\Z')


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique_pairs(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, 'DUPLICATE_JSON_KEY')
        result[k] = v
    return result


def reject_constant(value):
    raise ValueError('NONFINITE_JSON')


def blob_sha(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode('ascii') + b'\0' + raw).hexdigest()


def resolve(raw, expected_blob, gaps):
    require(type(raw) is bytes and len(raw) <= MAX_BYTES, 'CONTRACT_SIZE')
    require(type(expected_blob) is str and re.fullmatch(r'[0-9a-f]{40}', expected_blob), 'PIN_REQUIRED')
    require(blob_sha(raw) == expected_blob, 'BLOB_MISMATCH')
    d = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_pairs, parse_constant=reject_constant)
    require(type(d) is dict and d.get('schema') == SCHEMA, 'SCHEMA')
    for key in ('claim_allowed', 'automatic_execution', 'automatic_closure_allowed'):
        require(d.get(key) is False, 'UNSAFE_FLAG:' + key)
    require(type(d.get('groups')) is list and len(d['groups']) == 12, 'GROUP_COUNT')
    index, ids, selectors, lenses = {}, set(), set(), set()
    for g in d['groups']:
        require(type(g) is dict, 'GROUP_TYPE')
        ident, selector = g.get('id'), g.get('selector')
        require(type(ident) is str and GROUP.fullmatch(ident) and ident not in ids, 'GROUP_ID')
        require(type(selector) is str and SELECTOR.fullmatch(selector) and selector not in selectors, 'SELECTOR')
        require(ident[1:3] == selector[:2], 'GROUP_SELECTOR_MISMATCH')
        ids.add(ident); selectors.add(selector)
        for k in ('owner', 'purpose', 'gate', 'exit'):
            require(type(g.get(k)) is str and bool(g[k].strip()), 'GROUP_FIELD:' + k)
        for k in ('lenses', 'gap_types'):
            require(type(g.get(k)) is list and 0 < len(g[k]) <= 36 and all(type(v) is str and CODE.fullmatch(v) for v in g[k]), 'GROUP_LIST:' + k)
            require(len(set(g[k])) == len(g[k]), 'DUPLICATE_GROUP_LIST')
        lenses.update(g['lenses'])
        for gap in g['gap_types']:
            require(gap not in index, 'DUPLICATE_GAP')
            index[gap] = g
    require(len(index) == 36 and len(lenses) == 12, 'COVERAGE')
    require(type(gaps) is list and 0 < len(gaps) <= 36 and all(type(x) is str and CODE.fullmatch(x) for x in gaps), 'INPUT_GAPS')
    require(len(set(gaps)) == len(gaps), 'DUPLICATE_INPUT')
    require(all(x in index for x in gaps), 'UNMAPPED_GAP_REVIEW_REQUIRED')
    routes = []
    for gap in sorted(gaps):
        g = index[gap]
        routes.append({'gap': gap, 'group': g['id'], 'selector': 'ATLAS_OMEGA/FRONTIER/' + g['selector'], 'owner': g['owner'], 'purpose': g['purpose'], 'lenses': sorted(g['lenses']), 'gate': g['gate'], 'exit': g['exit'], 'claim_allowed': False})
    return {'schema': 'rafaelia.inverse-frontier-route-plan.v1', 'mode': 'PLAN_ONLY', 'source_blob': expected_blob, 'routes': routes, 'planned_directories': sorted({r['selector'] for r in routes}), 'directories_created': 0, 'automatic_execution': False, 'automatic_closure_allowed': False, 'claim_allowed': False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--contract', type=Path, required=True)
    p.add_argument('--expected-blob', required=True)
    p.add_argument('--gap', action='append', required=True)
    a = p.parse_args()
    try:
        with a.contract.open('rb') as f:
            raw = f.read(MAX_BYTES + 1)
        result = resolve(raw, a.expected_blob, a.gap)
    except (OSError, ValueError) as e:
        print(json.dumps({'state': 'BLOCKED', 'reason': str(e), 'claim_allowed': False}))
        return 2
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

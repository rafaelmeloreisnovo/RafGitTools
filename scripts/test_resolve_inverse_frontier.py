import json
import unittest
from resolve_inverse_frontier import resolve, blob_sha


def fixture():
    return {'schema': 'RAFAELIA_INVERSE_FRONTIER_USE_GROUPS_V1', 'claim_allowed': False, 'automatic_execution': False, 'automatic_closure_allowed': False, 'groups': [dict(id=f'G{i:02d}_TEST', selector=f'{i:02d}_TEST', owner='fixture', purpose='fixture', gate='test', exit='observed', lenses=[f'LENS_{i}'], gap_types=[f'GAP_{i}_{j}' for j in range(3)]) for i in range(1, 13)]}


def run(d, gaps=None):
    raw = json.dumps(d).encode()
    return resolve(raw, blob_sha(raw), gaps if gaps is not None else ['GAP_1_0'])


class Test(unittest.TestCase):
    def test_coverage(self):
        d = fixture(); r = run(d, [x for g in d['groups'] for x in g['gap_types']]); self.assertEqual(len(r['routes']), 36); self.assertEqual(len(r['planned_directories']), 12); self.assertEqual(r['directories_created'], 0)
    def test_order(self):
        self.assertEqual(run(fixture(), ['GAP_2_0','GAP_1_0']), run(fixture(), ['GAP_1_0','GAP_2_0']))
    def test_pin(self):
        with self.assertRaisesRegex(ValueError, 'BLOB_MISMATCH'): resolve(b'{}', '0'*40, ['GAP_1_0'])
    def test_unknown(self):
        with self.assertRaisesRegex(ValueError, 'UNMAPPED'): run(fixture(), ['UNKNOWN'])
    def test_duplicate_input(self):
        with self.assertRaisesRegex(ValueError, 'DUPLICATE_INPUT'): run(fixture(), ['GAP_1_0']*2)
    def test_traversal(self):
        d=fixture(); d['groups'][0]['selector']='../escape'
        with self.assertRaisesRegex(ValueError,'SELECTOR'): run(d)
    def test_duplicate_gap(self):
        d=fixture(); d['groups'][1]['gap_types'][0]='GAP_1_0'
        with self.assertRaisesRegex(ValueError,'DUPLICATE_GAP'): run(d)
    def test_claim(self):
        d=fixture(); d['claim_allowed']=True
        with self.assertRaisesRegex(ValueError,'UNSAFE_FLAG'): run(d)
    def test_execute(self):
        d=fixture(); d['automatic_execution']=True
        with self.assertRaisesRegex(ValueError,'UNSAFE_FLAG'): run(d)
    def test_close(self):
        d=fixture(); d['automatic_closure_allowed']=True
        with self.assertRaisesRegex(ValueError,'UNSAFE_FLAG'): run(d)
    def test_duplicate_key(self):
        raw=b'{"schema":1,"schema":2}'
        with self.assertRaisesRegex(ValueError,'DUPLICATE_JSON_KEY'): resolve(raw,blob_sha(raw),['GAP_1_0'])
    def test_route_context(self):
        route = run(fixture())['routes'][0]
        self.assertEqual(route['purpose'], 'fixture')
        self.assertEqual(route['lenses'], ['LENS_1'])
    def test_nonfinite(self):
        raw=b'{"unused":NaN}'
        with self.assertRaisesRegex(ValueError, 'NONFINITE_JSON'): resolve(raw,blob_sha(raw),['GAP_1_0'])
    def test_mismatched_selector(self):
        d=fixture(); d['groups'][0]['selector']='12_OTHER'
        with self.assertRaisesRegex(ValueError,'GROUP_SELECTOR_MISMATCH'): run(d)

if __name__ == '__main__': unittest.main()

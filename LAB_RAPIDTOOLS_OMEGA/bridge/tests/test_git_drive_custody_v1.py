import tempfile
import unittest
from pathlib import Path
import git_drive_custody_v1 as c


class Fake:
    def __init__(self, raw):
        self.raw = raw
        self.dest = None
        self.shared = False
        self.conflict = False
        self.corrupt = False
        self.creates = 0

    def meta(self, ident):
        m = dict(id=ident, ownedByMe=True, shared=self.shared, trashed=False, permissions=[dict(type='user', role='owner')])
        if ident == 'folder':
            return dict(m, mimeType=c.FOLDER, capabilities=dict(canAddChildren=True))
        return dict(m, parents=['folder'], name='copy.bin', mimeType='application/octet-stream', size=str(len(self.raw)))

    def matches(self, folder, name):
        return ['existing'] if self.conflict else ['reserved'] if self.dest is not None else []

    def source(self, p):
        return self.raw

    def reserve(self):
        return 'reserved'

    def create(self, p, ident, raw):
        self.creates += 1
        self.dest = raw

    def readback(self, ident):
        return self.dest + b'x' if self.corrupt else self.dest


class Custody(unittest.TestCase):
    def setUp(self):
        self.raw = b'example bytes\0'
        self.p = dict(schema=c.SCHEMA, repo='owner/repo', commit='a'*40, path='src/example', blob=c.git_blob(self.raw), size=len(self.raw), folder='folder', name='copy.bin', classification='OPERATOR_AUTHORIZED_NON_SECRET', expires_at=200, claim_allowed=False)
        self.f = Fake(self.raw)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def execute(self):
        return c.run(self.p, c.validate(self.p, 100), self.tmp.name, self.f, lambda: 100)

    def test_roundtrip_and_no_retry(self):
        r = self.execute()
        self.assertEqual(r['source_sha256'], r['destination_sha256'])
        self.assertFalse(r['claim_allowed'])
        self.assertEqual(len(list(Path(self.tmp.name).glob('*.json'))), 2)
        with self.assertRaisesRegex(ValueError, 'RECONCILE_EXISTING_INTENT'):
            self.execute()
        self.assertEqual(self.f.creates, 1)

    def test_wrong_confirm(self):
        with self.assertRaisesRegex(ValueError, 'CONFIRM_EXACT_PLAN'):
            c.run(self.p, 'wrong', self.tmp.name, self.f, lambda: 100)
        self.assertEqual(self.f.creates, 0)

    def test_acl(self):
        self.f.shared = True
        with self.assertRaisesRegex(ValueError, 'DESTINATION_ACL'):
            self.execute()
        self.assertEqual(self.f.creates, 0)

    def test_collision(self):
        self.f.conflict = True
        with self.assertRaisesRegex(ValueError, 'NAME_COLLISION'):
            self.execute()
        self.assertEqual(self.f.creates, 0)

    def test_source_mismatch(self):
        self.f.raw = b'wrong bytes!!'
        with self.assertRaisesRegex(ValueError, 'SOURCE_BYTES'):
            self.execute()
        self.assertEqual(self.f.creates, 0)

    def test_corrupt_readback_retains_intent(self):
        self.f.corrupt = True
        with self.assertRaisesRegex(ValueError, 'DESTINATION_READBACK'):
            self.execute()
        self.assertEqual(len(list(Path(self.tmp.name).glob('*.intent.json'))), 1)
        self.assertEqual(len(list(Path(self.tmp.name).glob('*.receipt.json'))), 0)
        with self.assertRaisesRegex(ValueError, 'RECONCILE_EXISTING_INTENT'):
            self.execute()
        self.assertEqual(self.f.creates, 1)

    def test_invalid_plans(self):
        for change in (dict(path='../secret'), dict(repo='owner/..'), dict(commit='main'), dict(size=True), dict(size=c.LIMIT+1), dict(claim_allowed=True), dict(expires_at=100), dict(classification='unknown'), dict(name='x/y')):
            with self.subTest(change=change), self.assertRaises(ValueError):
                c.validate(dict(self.p, **change), 100)

    def test_expiry_after_source(self):
        ticks = iter([100, 100, 200])
        with self.assertRaisesRegex(ValueError, 'EXPIRY'):
            c.run(self.p, c.validate(self.p, 100), self.tmp.name, self.f, lambda: next(ticks))
        self.assertEqual(self.f.creates, 0)

    def test_acl_changed_before_upload(self):
        original = self.f.reserve
        def reserve():
            self.f.shared = True
            return original()
        self.f.reserve = reserve
        with self.assertRaisesRegex(ValueError, 'DESTINATION_ACL_CHANGED'):
            self.execute()
        self.assertEqual(self.f.creates, 0)

    def test_lfs_not_payload(self):
        self.f.raw = b'version https://git-lfs.github.com/spec/v1\n'
        self.p.update(blob=c.git_blob(self.f.raw), size=len(self.f.raw))
        with self.assertRaisesRegex(ValueError, 'LFS_POINTER'):
            self.execute()
        self.assertEqual(self.f.creates, 0)

    def test_git_tree_exact_path(self):
        t = c.Transport('fake', 'fake')
        objects = iter([dict(sha=self.p['commit'], tree=dict(sha='b'*40)), dict(sha='b'*40, truncated=False, tree=[dict(path='src', type='tree', mode='040000', sha='c'*40)]), dict(sha='c'*40, truncated=False, tree=[dict(path='example', type='blob', mode='100644', sha=self.p['blob'], size=len(self.raw))]), dict(sha=self.p['blob'], size=len(self.raw), encoding='base64', content=c.base64.b64encode(self.raw).decode())])
        t.request = lambda *args, **kwargs: next(objects)
        self.assertEqual(t.source(self.p), self.raw)

    def test_symlink_rejected(self):
        t = c.Transport('fake', 'fake')
        objects = iter([dict(sha=self.p['commit'], tree=dict(sha='b'*40)), dict(sha='b'*40, truncated=False, tree=[dict(path='src', type='blob', mode='120000', sha='c'*40)])])
        t.request = lambda *args, **kwargs: next(objects)
        with self.assertRaisesRegex(ValueError, 'NOT_TREE'):
            t.source(self.p)


if __name__ == '__main__':
    unittest.main()

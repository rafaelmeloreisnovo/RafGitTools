import copy
import importlib.util
from pathlib import Path
import tempfile
import time
import unittest
import uuid

spec = importlib.util.spec_from_file_location("worker", Path(__file__).parents[1] / "scoped_drive_worker_v1.py")
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)

class Fake:
    def __init__(self):
        self.calls = []
    def page(self, root, cursor):
        self.calls.append((root, cursor))
        if root == "root1" and cursor is None:
            return {"files": [{"id": "folder1", "name": "Geometria", "mimeType": w.FOLDER, "parents": ["root1"]}], "nextPageToken": "p2"}
        if root == "root1":
            return {"files": [{"id": "shortcut1", "name": "Atalho", "mimeType": "application/vnd.google-apps.shortcut", "parents": ["root1"]}]}
        if root == "folder1":
            return {"files": [{"id": "f1", "name": "Triângulo Ω", "mimeType": "text/plain", "parents": ["folder1"]}]}
        raise AssertionError("OUTSIDE_SCOPE")

class Gates(unittest.TestCase):
    def setUp(self):
        self.now = int(time.time())
        self.p = {"schema": w.SCHEMA, "request_id": str(uuid.uuid4()), "root_alias": "atlas",
                  "operations": ["FIND_NAME", "INDEX_LEXICAL_NAME", "LIST", "TREE"], "query": "TRIÂNGULO",
                  "depth": 2, "max_items": 10, "expires_at": self.now + 300, "claim_allowed": False}
        self.c = {"roots": {"atlas": "root1"}}
        self.k = b"x" * 32
    def approve(self):
        return w.approve(self.p, self.c, self.k, w.digest(self.p), self.now)
    def test_scope(self):
        f = Fake()
        r = w.scan(self.p, "root1", f)
        self.assertEqual(len(r["outputs"]["LIST"]), 2)
        self.assertEqual(r["outputs"]["FIND_NAME"][0]["id"], "f1")
        self.assertEqual(r["outputs"]["INDEX_LEXICAL_NAME"]["triângulo"], ["f1"])
        self.assertEqual(f.calls, [("root1", None), ("root1", "p2"), ("folder1", None)])
    def test_changed_plan(self):
        a = self.approve()
        self.p["depth"] = 3
        with self.assertRaises(ValueError): w.verify(self.p, self.c, a, self.k, self.now)
    def test_changed_root(self):
        a = self.approve()
        self.c["roots"]["atlas"] = "other"
        with self.assertRaises(ValueError): w.verify(self.p, self.c, a, self.k, self.now)
    def test_expired(self):
        a = self.approve()
        with self.assertRaises(ValueError): w.verify(self.p, self.c, a, self.k, self.now + 301)
    def test_forged(self):
        a = self.approve()
        a["mac"] = "0" * 64
        with self.assertRaises(ValueError): w.verify(self.p, self.c, a, self.k, self.now)
    def test_shell(self):
        self.p["operations"] = ["SHELL"]
        with self.assertRaises(ValueError): w.validate(self.p)
    def test_duplicate_json(self):
        with self.assertRaises(ValueError): w.parse(b'{"a":1,"a":2}')
    def test_budget(self):
        self.p["max_items"] = 1
        with self.assertRaises(ValueError): w.scan(self.p, "root1", Fake())
    def test_parent_mismatch(self):
        class Wrong:
            def page(self, *args):
                return {"files": [{"id":"f1","name":"x","mimeType":"text/plain","parents":["other"]}]}
        with self.assertRaises(ValueError): w.scan(self.p, "root1", Wrong())
    def test_replay(self):
        with tempfile.TemporaryDirectory() as d:
            a = self.approve()
            receipt = w.run(self.p, self.c, a, self.k, Fake(), d, self.now)
            self.assertEqual(receipt["state"], "LOCAL_READBACK_ONLY")
            f = Fake()
            with self.assertRaises(Exception): w.run(self.p, self.c, a, self.k, f, d, self.now)
            self.assertEqual(f.calls, [])
    def test_expiry_stops_before_network(self):
        self.p["expires_at"] = int(time.time()) - 1
        f = Fake()
        with self.assertRaises(ValueError): w.scan(self.p, "root1", f)
        self.assertEqual(f.calls, [])
    def test_incomplete(self):
        class Wrong:
            def page(self, *args): return {"incompleteSearch": True, "files":[]}
        with self.assertRaises(ValueError): w.scan(self.p, "root1", Wrong())

if __name__ == "__main__": unittest.main()

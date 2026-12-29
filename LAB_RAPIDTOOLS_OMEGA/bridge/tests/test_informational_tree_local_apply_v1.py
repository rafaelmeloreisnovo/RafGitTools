import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from LAB_RAPIDTOOLS_OMEGA.bridge import informational_tree_local_apply_v1 as apply
from LAB_RAPIDTOOLS_OMEGA.bridge.informational_tree_plan_v1 import compile_plan
from LAB_RAPIDTOOLS_OMEGA.bridge.scoped_drive_worker_v1 import digest


class LocalTreeApplyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.secret = b"x" * 32
        self.source = {
            "schema": "rafaelia.scoped-drive-result.v1",
            "scope": "METADATA_NAMES_ONLY_DEPTH_BOUNDED_NONATOMIC",
            "plan_sha256": "a" * 64,
            "observed_items": 1,
            "outputs": {"TREE": [
                {"id": "f1", "parent": "root1", "name": "龍/Ω.json",
                 "mime": "application/json", "depth": 1,
                 "size": "42", "modified_time": None}
            ]},
            "claim_allowed": False,
        }
        self.plan = compile_plan(self.source, "private_test")

    def approval(self, root=None):
        return apply.approve(self.source, self.plan, root or self.root, self.secret,
                             digest(self.plan), int(time.time()) + 60)

    def test_materialize_readback_and_replay_block(self):
        approval = self.approval()
        result = apply.apply_local(self.source, self.plan, self.root, approval, self.secret)
        job = self.root / result["job"]
        expected = {"/".join(parts) for parts in apply.exact_plan(self.source, self.plan)}
        actual = {str(p.relative_to(job)) for p in job.rglob("*") if p.is_dir()}
        self.assertEqual(expected, actual)
        self.assertEqual(result["tree_directories"], len(expected))
        self.assertEqual(result["directories_created"], len(expected) + 1)
        self.assertEqual(result["drive_writes"], 0)
        self.assertEqual(result["payloads_copied"], 0)
        self.assertFalse(result["claim_allowed"])
        self.assertTrue((job / "receipt.json").is_file())
        with self.assertRaises(FileExistsError):
            apply.apply_local(self.source, self.plan, self.root, approval, self.secret)

    def test_tampered_plan_rejected_before_write(self):
        approval = self.approval()
        self.plan["entries"][0]["planned_directories"].append("TREE/../../escape")
        with self.assertRaisesRegex(ValueError, "PLAN_MISMATCH"):
            apply.apply_local(self.source, self.plan, self.root, approval, self.secret)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_forged_approval_and_wrong_digest(self):
        approval = self.approval() | {"mac": "0" * 64}
        with self.assertRaisesRegex(ValueError, "APPROVAL_MAC"):
            apply.apply_local(self.source, self.plan, self.root, approval, self.secret)
        with self.assertRaisesRegex(ValueError, "CONFIRM_EXACT_PLAN"):
            apply.approve(self.source, self.plan, self.root, self.secret,
                          "0" * 64, int(time.time()) + 60)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_root_and_source_binding(self):
        approval = self.approval()
        with tempfile.TemporaryDirectory() as other:
            with self.assertRaisesRegex(ValueError, "APPROVAL_BINDING"):
                apply.apply_local(self.source, self.plan, other, approval, self.secret)
            self.assertEqual(list(Path(other).iterdir()), [])
        with self.assertRaisesRegex(ValueError, "APPROVAL_BINDING"):
            apply.apply_local(self.source | {"pages": 2}, self.plan, self.root,
                              approval, self.secret)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_expired_and_insecure_root(self):
        approval = self.approval()
        with patch.object(apply.time, "time", return_value=approval["expires_at"]):
            with self.assertRaisesRegex(ValueError, "EXPIRED_OR_TOO_LONG"):
                apply.apply_local(self.source, self.plan, self.root, approval, self.secret)
        self.root.chmod(0o755)
        try:
            with self.assertRaisesRegex(ValueError, "PRIVATE_DIR_MODE_0700"):
                self.approval()
        finally:
            self.root.chmod(0o700)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_preexisting_symlink_is_not_followed(self):
        approval = self.approval()
        with tempfile.TemporaryDirectory() as other:
            target = Path(other)
            (self.root / ("TREE_APPLY__" + digest(self.plan))).symlink_to(
                target, target_is_directory=True)
            with self.assertRaises(FileExistsError):
                apply.apply_local(self.source, self.plan, self.root, approval, self.secret)
            self.assertEqual(list(target.iterdir()), [])

    def test_partial_failure_requires_reconciliation(self):
        approval = self.approval()
        real_mkdir = os.mkdir
        def injected(path, *args, **kwargs):
            if path == "TREE":
                raise OSError("synthetic fault")
            return real_mkdir(path, *args, **kwargs)
        with patch.object(apply.os, "mkdir", side_effect=injected):
            with self.assertRaisesRegex(OSError, "synthetic fault"):
                apply.apply_local(self.source, self.plan, self.root, approval, self.secret)
        job = self.root / ("TREE_APPLY__" + digest(self.plan))
        self.assertTrue(job.is_dir())
        self.assertFalse((job / "receipt.json").exists())
        with self.assertRaises(FileExistsError):
            apply.apply_local(self.source, self.plan, self.root, approval, self.secret)

    def test_item_budget(self):
        row = self.source["outputs"]["TREE"][0]
        source = self.source | {"observed_items": 101, "outputs": {"TREE": [
            row | {"id": "f" + str(i)} for i in range(101)
        ]}}
        with self.assertRaisesRegex(ValueError, "APPLY_ITEM_LIMIT"):
            apply.exact_plan(source, compile_plan(source, "private_test"))


if __name__ == "__main__":
    unittest.main()

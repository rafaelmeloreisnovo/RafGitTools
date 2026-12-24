"""Synthetic negative controls for the limited live receipt validator."""
import copy
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "tools/validate_live_human_impact_receipt.py"

class LiveReceiptTest(unittest.TestCase):
    def setUp(self):
        self.base = {
            "schema": "rafaelia.live-cross-repo-human-impact-receipt.v1",
            "receipt_state": "LIVE_CROSS_REPO_READBACK_LIMITED",
            **{k: False for k in ("claim_allowed", "ethical_certification", "legal_certification",
                                  "clinical_certification", "child_safety_certification", "deployment_authorized")},
            "control_plane": {"revision": "a"*40, "sha256": "b"*64},
            "transport": {"revision": "c"*40, "contract_sha256": "d"*64},
            "consumer": {"revision": "e"*40, "sha256": "f"*64},
            "external_authority_gaps": {"independent_human_review": "TOKEN_VAZIO", "provider_main_enforcement": "TOKEN_VAZIO"},
            "execution_evidence": {"github_run_id": "123", "github_run_attempt": "1", "github_workflow": "synthetic"},
            "guards": ["FIXTURE != LIVE", "LOCAL_PASS != HUMAN_IMPACT_PASS", "CI_PASS != ETHICAL_CERTIFICATION",
                       "SELF_REVIEW != INDEPENDENT_REVIEW", "TOKEN_VAZIO != PASS"]
        }
    def run_validator(self, data):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder)/"fixture.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            return subprocess.run([sys.executable, str(VALIDATOR), str(path)], capture_output=True, text=True)
    def test_valid_shape_is_not_live_evidence(self):
        self.assertEqual(0, self.run_validator(self.base).returncode)
    def test_negative_controls(self):
        for section, key, value in (
            ("execution_evidence", "github_run_id", None),
            ("execution_evidence", "github_run_id", False),
            ("execution_evidence", "github_run_attempt", "0"),
            ("execution_evidence", "github_workflow", " "),
            ("control_plane", "revision", "a"*40+"\n"),
            ("transport", "contract_sha256", "TOKEN_VAZIO"),
            ("consumer", "sha256", None),
        ):
            with self.subTest(section=section, key=key, value=value):
                data = copy.deepcopy(self.base)
                data[section][key] = value
                result = self.run_validator(data)
                self.assertNotEqual(0, result.returncode)
                self.assertIn("FAIL:", result.stderr)
                self.assertNotIn("Traceback", result.stderr)

if __name__ == "__main__":
    unittest.main()

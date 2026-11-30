"""Regression cases for fail-closed cross-repository review (#387)."""
import copy
import importlib.util
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("impact", ROOT / "tools/validate_cross_repo_impact_review.py")
assert SPEC and SPEC.loader
impact = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(impact)

class MalformedImpactTest(unittest.TestCase):
    def test_invalid_types_return_typed_errors(self):
        base = json.loads((ROOT / "fixtures/cross_repo_impact/positive.v1.json").read_text())
        self.assertEqual([], impact.validate(base))
        cases = [
            (("schema_version",), True, "SCHEMA_VERSION_UNSUPPORTED"),
            (("claim_allowed_from_interop",), "false", "CLAIM_FLAG_INVALID"),
            (("change_classes",), [{}], "CHANGE_CLASSES_INVALID"),
            (("observations", "artifacts", 0, "revision_id"), [], "ARTIFACT_FIELDS_INVALID"),
            (("observations", "devices"), [{"receipt_id": [], "role": "arm64-modern"}], "DEVICE_RECEIPT_INVALID"),
            (("observations", "metric_series", 0, "input_id"), {}, "METRIC_SERIES_ROW_INVALID"),
            (("observations", "provider", "head_sha"), None, "PROVIDER_HEAD_INVALID"),
            (("observations", "provider"), {"provider_enforcement_observed": True}, "PROVIDER_CONTEXT_UNBOUND"),
        ]
        for path, value, expected in cases:
            with self.subTest(path=path):
                data = copy.deepcopy(base)
                target = data
                for part in path[:-1]:
                    target = target[part]
                target[path[-1]] = value
                self.assertIn(expected, {item["code"] for item in impact.validate(data)})

if __name__ == "__main__":
    unittest.main()

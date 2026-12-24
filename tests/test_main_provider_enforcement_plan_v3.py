import copy
import importlib.util
import json
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "validate_main_provider_enforcement_plan_v3",
    ROOT / "scripts" / "validate_main_provider_enforcement_plan_v3.py",
)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class MainProviderEnforcementPlanV3Tests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(
            (ROOT / "contracts" / "MAIN_PROVIDER_ENFORCEMENT_PLAN_20260907.v3.json").read_text(encoding="utf-8")
        )
        self.start = ROOT / ".github" / "workflows" / "START.yml"

    def test_canonical_plan_passes(self):
        self.assertEqual([], MODULE.validate(self.data))

    def test_only_start_is_global_with_exact_scoped_workflows(self):
        self.assertEqual(MODULE.EXPECTED_ACTIVE_YAMLS, MODULE._active_yaml_paths())
        self.assertEqual(self.start, MODULE.EXPECTED_ACTIVE_YAMLS[0])
        self.assertEqual(11, len(MODULE.EXPECTED_ACTIVE_YAMLS))
        self.assertIn(
            ROOT / ".github/workflows/rafaelia-agent-workspace-scoped.yml",
            MODULE.EXPECTED_ACTIVE_YAMLS,
        )
        self.assertIn(
            ROOT / ".github/workflows/debianum-metadata-guard.yml",
            MODULE.EXPECTED_ACTIVE_YAMLS,
        )
        self.assertIn(
            ROOT / ".github/workflows/rafaelia-provider-enforcement.yml",
            MODULE.EXPECTED_ACTIVE_YAMLS,
        )
        self.assertIn(
            ROOT / ".github/workflows/drive-snapshot-solo-apk.yml",
            MODULE.EXPECTED_ACTIVE_YAMLS,
        )

    def test_checkvalidation_is_exact_develop_scoped_read_only_lane(self):
        workflow = ROOT / ".github" / "workflows" / "checkvalidation.yml"
        text = workflow.read_text(encoding="utf-8")
        self.assertIn("branches: [develop]", text)
        self.assertIn("permissions:\n  contents: read", text)
        self.assertNotIn("contents: write", text)
        self.assertNotIn("pull_request:\n    branches: [main", text)
        self.assertIn("persist-credentials: false", text)
        self.assertEqual(workflow, ROOT / ".github" / "workflows" / "checkvalidation.yml")

    def test_new_active_yaml_is_falsifier_not_silent_promotion(self):
        extra = ROOT / ".github/workflows/unknown.yml"
        with mock.patch.object(MODULE, "_active_yaml_paths",
                               return_value=MODULE.EXPECTED_ACTIVE_YAMLS + [extra]):
            self.assertTrue(any("active workflow set" in error
                                for error in MODULE.validate(self.data)))

    def test_missing_scoped_workflow_fails_closed(self):
        with mock.patch.object(MODULE, "_active_yaml_paths",
                               return_value=[self.start]):
            self.assertTrue(any("active workflow set" in error
                                for error in MODULE.validate(self.data)))

    def test_start_pull_request_scope_is_unfiltered_and_targets_main(self):
        scope = MODULE._pull_request_properties(self.start.read_text(encoding="utf-8"))
        self.assertTrue(scope["present"])
        self.assertFalse(scope["path_filtered"])
        self.assertTrue(scope["targets_main"])

    def test_global_required_jobs_are_only_start_core(self):
        expected = {"plan", "topology", "coherence", "receipt"}
        actual = {item["job_id"] for item in self.data["required_status_checks_global"]}
        self.assertEqual(expected, actual)
        text = self.start.read_text(encoding="utf-8")
        for item in self.data["required_status_checks_global"]:
            self.assertEqual(".github/workflows/START.yml", item["workflow_path"])
            self.assertTrue(MODULE._job_declared(text, item["job_id"]))

    def test_receipt_is_unconditional_closure_surface(self):
        text = self.start.read_text(encoding="utf-8")
        receipt = MODULE._block(text, "receipt:", 2)
        self.assertIn("if: always()", receipt)

    def test_conditional_lanes_cannot_be_provider_global(self):
        for item in self.data["specialized_conditional_lanes"]:
            self.assertFalse(item["provider_required_globally"])
            self.assertEqual("TOKEN_VAZIO_NOT_SELECTED", item["skip_state"])

        broken = copy.deepcopy(self.data)
        broken["specialized_conditional_lanes"][0]["provider_required_globally"] = True
        errors = MODULE.validate(broken)
        self.assertTrue(any("conditional lane cannot be provider-global" in error for error in errors))

    def test_archived_legacy_workflow_cannot_become_global_required(self):
        broken = copy.deepcopy(self.data)
        broken["required_status_checks_global"][0]["workflow_path"] = ".github/workflows-legacy-20260907/ci.yml"
        errors = MODULE.validate(broken)
        self.assertTrue(any("must bind to START.yml" in error for error in errors))

    def test_provider_authority_cannot_be_fabricated(self):
        broken = copy.deepcopy(self.data)
        broken["provider_enforcement_active"] = True
        broken["application_boundary"]["administration_write_proven"] = True
        errors = MODULE.validate(broken)
        self.assertTrue(any("provider_enforcement_active" in error for error in errors))
        self.assertTrue(any("administration_write_proven" in error for error in errors))

    def test_v2_and_v1_remain_preserved_history(self):
        self.assertEqual(
            "contracts/MAIN_PROVIDER_ENFORCEMENT_PLAN_20260907.v2.json",
            self.data["supersedes"],
        )
        self.assertTrue((ROOT / self.data["supersedes"]).is_file())
        self.assertTrue((ROOT / "contracts" / "MAIN_PROVIDER_ENFORCEMENT_PLAN_20260830.v1.json").is_file())


if __name__ == "__main__":
    unittest.main()

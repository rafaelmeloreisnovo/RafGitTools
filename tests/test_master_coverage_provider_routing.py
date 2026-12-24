from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "START.yml"
CONFIG = ROOT / "configs" / "provider-actions-preflight.once.json"


class MasterCoverageProviderRoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.workflow = WORKFLOW.read_text(encoding="utf-8")
        cls.config = json.loads(CONFIG.read_text(encoding="utf-8"))

    def test_one_shot_targets_exact_private_coverage_commit(self) -> None:
        self.assertEqual(
            self.config["target_repository"],
            "rafaelmeloreisnovo/Rafaelia_Private",
        )
        self.assertRegex(self.config["target_commit"], r"^[0-9a-f]{40}$")
        self.assertEqual(self.config["task"], "master_coverage_import")
        self.assertFalse(self.config["write_allowed"])
        self.assertFalse(self.config["claim_allowed"])
        self.assertTrue(self.config["exact_target_sha_required"])

    def test_workflow_keeps_closed_task_to_repository_pairs(self) -> None:
        self.assertIn(
            'river7_offline requires rafaelmeloreisnovo/ChipQuantum',
            self.workflow,
        )
        self.assertIn(
            'master_coverage_import requires rafaelmeloreisnovo/Rafaelia_Private',
            self.workflow,
        )
        self.assertIn('case "$target_task" in', self.workflow)
        self.assertIn('case "$TARGET_TASK" in', self.workflow)

    def test_master_import_runs_against_checked_out_target_only(self) -> None:
        self.assertIn("python3 scripts/import_master_coverage.py", self.workflow)
        self.assertIn("--source-root target", self.workflow)
        self.assertIn('--source-repo "$TARGET_REPOSITORY"', self.workflow)
        self.assertIn('--source-sha "$TARGET_SHA"', self.workflow)
        self.assertIn(
            "artifacts/MASTER_COVERAGE_IMPORT_RECEIPT.json",
            self.workflow,
        )

    def test_private_checkout_remains_read_only_and_exact(self) -> None:
        self.assertIn("token: ${{ secrets.PAT_ACTIONS }}", self.workflow)
        self.assertIn("persist-credentials: false", self.workflow)
        self.assertIn('observed="$(git -C target rev-parse HEAD)"', self.workflow)
        self.assertIn('[[ "$observed" == "$TARGET_SHA" ]]', self.workflow)

    def test_no_generic_repository_execution_pair_is_introduced(self) -> None:
        allowed_tasks = set(
            re.findall(
                r"^\s{16}(river7_offline|master_coverage_import)\)$",
                self.workflow,
                flags=re.MULTILINE,
            )
        )
        self.assertEqual(
            allowed_tasks,
            {"river7_offline", "master_coverage_import"},
        )
        provider_job_marker = (
            "\n  provider_actions:\n"
            "    name: '08A · Provider actions / exact cross-repo read-only'\n"
        )
        provider_lane = self.workflow.split(provider_job_marker, 1)[1].split(
            "\n  provider_environments:\n", 1
        )[0]
        self.assertNotIn("eval ", provider_lane)
        self.assertNotIn("TARGET_TASK_CMD", provider_lane)

    def test_single_general_root_with_allowlisted_scoped_workflows(self) -> None:
        # START owns general orchestration. The ten specialized, path/branch-
        # constrained workflows are separate evidence lanes, not extra roots.
        workflow_dir = ROOT / ".github" / "workflows"
        expected_scoped = {
            "checkvalidation.yml": (
                "  pull_request:\\n    branches: [develop]",
                "  workflow_dispatch:",
                "  schedule:",
                "permissions:\\n  contents: read",
                "persist-credentials: false",
                "python3 checkvalidation/check.py --profile checkvalidation/profiles/rafgittools.v1.json",
            ),
            "drive-snapshot-solo-apk.yml": (
                "  pull_request:\n    paths:",
                "      - 'standalone/drive-snapshot/**'",
                "      - '.github/workflows/drive-snapshot-solo-apk.yml'",
                "  workflow_dispatch:",
            ),
            "ci-rapidtools-semantic-l0.yml": (
                "  pull_request:\n    paths:",
                "      - 'LAB_RAPIDTOOLS_OMEGA/core/raf_semantic_gate.*'",
                "      - 'LAB_RAPIDTOOLS_OMEGA/tests/test_semantic_gate.c'",
                "      - 'LAB_RAPIDTOOLS_OMEGA/scripts/verify_semantic_gate.sh'",
                "      - 'LAB_RAPIDTOOLS_OMEGA/docs/SEMANTIC_GATE_L0_V1.md'",
                "  workflow_dispatch:",
            ),
            "debianum-metadata-guard.yml": (
                "  pull_request:\n    paths:",
                "      - 'scripts/drive_debianum_*'",
                "      - 'tools/github_metadata_page_cursor_v1.py'",
                "  workflow_dispatch:",
            ),
            "ci-android-atlas-consumer.yml": (
                "  pull_request:\n    branches: [main]\n    paths:",
            ),
            "rafaelia-agent-workspace-scoped.yml": (
                "  pull_request:\n    paths:",
                "      - 'app/src/main/kotlin/com/rafgittools/ui/screens/home/HomeScreen.kt'",
                "  workflow_dispatch:",
            ),
            "rafaelia-middlefield-bridge-scoped.yml": (
                "  pull_request:\n    paths:",
                "      - lab/rafaelia-middlefield-bridge-20261031-hold",
            ),
            "rafaelia-provider-enforcement.yml": (
                "  pull_request:\n    branches: [main]\n    paths:",
                "      - 'scripts/ci/rafaelia_provider_ruleset_v1.py'",
                "      - 'tests/test_rafaelia_provider_ruleset_v1.py'",
                "  workflow_dispatch:",
            ),
            "rafaelia-rapidtools-lab-scoped.yml": (
                "      - lab/rafaelia-rapidtools-arm32-arm64-20261031-hold",
                "    paths:",
            ),
            "rafgittools-apk-canary.yml": (
                "      - fix/android-apk-ci-topology-20261031-hold",
                "    paths:",
            ),
            "ci-rapidtools-semantic-l0.yml": (
                "  pull_request:\n    paths:",
                "      - 'LAB_RAPIDTOOLS_OMEGA/core/raf_semantic_gate.*'",
                "      - '.github/workflows/ci-rapidtools-semantic-l0.yml'",
                "  workflow_dispatch:",
            ),
        }
        observed = {
            p.name for p in workflow_dir.glob("*.y*ml")
        }
        self.assertEqual(observed, {"START.yml", *expected_scoped})
        self.assertTrue(WORKFLOW.is_file())
        for filename, required_scopes in expected_scoped.items():
            content = (workflow_dir / filename).read_text(encoding="utf-8")
            self.assertIn("on:\n", content, filename)
            self.assertIn("permissions:\n  contents: read\n", content, filename)
            self.assertNotIn("  workflow_call:", content, filename)
            for scope in required_scopes:
                self.assertIn(scope, content, filename)


if __name__ == "__main__":
    unittest.main()

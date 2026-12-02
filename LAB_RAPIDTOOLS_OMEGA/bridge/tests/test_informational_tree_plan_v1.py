import importlib.util
from pathlib import Path
import unittest


MODULE = Path(__file__).parents[1] / "informational_tree_plan_v1.py"
SPEC = importlib.util.spec_from_file_location("tree_plan", MODULE)
tree_plan = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tree_plan)


def source(rows):
    return {
        "schema": "rafaelia.scoped-drive-result.v1",
        "plan_sha256": "a" * 64,
        "scope": "METADATA_NAMES_ONLY_DEPTH_BOUNDED_NONATOMIC",
        "outputs": {"TREE": rows},
        "claim_allowed": False,
    }


class InformationalTreePlanTests(unittest.TestCase):
    def test_compiles_names_relations_and_reverse_feedback_without_writes(self):
        plan = tree_plan.compile_plan(source([
            {"id": "folder1", "parent": "root1", "name": "Geometria", "mime": tree_plan.FOLDER_MIME,
             "depth": 1, "size": None, "modified_time": "2026-12-02T00:00:00Z"},
            {"id": "f1", "parent": "folder1", "name": "Triângulo Ω.json", "mime": "application/json",
             "depth": 2, "size": "42", "modified_time": None},
        ]), "private_drive_tree")

        self.assertEqual(plan["mode"], "PLAN_ONLY")
        self.assertEqual(plan["execution"], {
            "directories_created": 0, "files_created": 0, "drive_writes": 0, "payloads_copied": 0,
        })
        self.assertIn("Tri%C3%A2ngulo%20%CE%A9.json__ID__f1", plan["entries"][1]["expansion_directory"])
        self.assertEqual(plan["reverse_feedback"][0]["propagation"], "CHILD_TO_PARENT_DELTA_ONLY")
        self.assertEqual(plan["aggregates"]["typed_gap_counts"], {
            "MODIFIED_TIME_NOT_OBSERVED": 1, "SIZE_NOT_OBSERVED": 1,
        })
        self.assertFalse(plan["claim_allowed"])

    def test_rejects_source_without_tree(self):
        with self.assertRaisesRegex(ValueError, "TREE_REQUIRED"):
            tree_plan.compile_plan(source([]) | {"outputs": {}}, "x")

    def test_rejects_claim_promotion(self):
        with self.assertRaisesRegex(ValueError, "SOURCE_CLAIM"):
            tree_plan.compile_plan(source([]) | {"claim_allowed": True}, "x")

    def test_rejects_duplicate_identity(self):
        row = {"id": "f1", "parent": "root1", "name": "x", "mime": "text/plain",
               "depth": 1, "size": None, "modified_time": None}
        with self.assertRaisesRegex(ValueError, "ROW_ID"):
            tree_plan.compile_plan(source([row, dict(row)]), "x")


if __name__ == "__main__":
    unittest.main()

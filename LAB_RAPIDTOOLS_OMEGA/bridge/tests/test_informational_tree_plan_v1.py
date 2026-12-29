import importlib.util
from pathlib import Path
import unittest
import tempfile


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


    @staticmethod
    def row(ident="f1", parent="root1", name="x", depth=1, mime="text/plain"):
        return {"id": ident, "parent": parent, "name": name, "mime": mime,
                "depth": depth, "size": None, "modified_time": None}

    def test_delimiter_collision_is_removed(self):
        rows = [self.row("c", name="a__ID__b"), self.row("b__ID__c", name="a")]
        entries = tree_plan.compile_plan(source(rows), "x")["entries"]
        self.assertNotEqual(entries[0]["expansion_directory"], entries[1]["expansion_directory"])
        self.assertEqual(entries[0]["display_name"], "a__ID__b")

    def test_long_unicode_components_are_bounded_and_reconstructible(self):
        row = self.row("a" * 256, name="龍" * 1000, mime="x" * 1000)
        entry = tree_plan.compile_plan(source([row]), "x")["entries"][0]
        for path in entry["planned_directories"]:
            self.assertTrue(all(len(part.encode("utf-8")) <= 255 for part in path.split("/")))
        self.assertEqual(entry["display_name"], row["name"])
        self.assertEqual(entry["source_mime"], row["mime"])
        self.assertEqual(entry["node_id"], row["id"])
        self.assertIn("__SHA256__", entry["expansion_directory"])

    def test_rejects_bad_parent_and_depth(self):
        cases = [
            ([self.row(depth=2)], "PARENT_DEPTH_OR_KIND"),
            ([self.row("p"), self.row("c", parent="p", depth=2)], "PARENT_DEPTH_OR_KIND"),
            ([self.row("p", parent="p")], "ROW_PARENT"),
            ([self.row("a"), self.row("b", parent="root2")], "MULTIPLE_ROOTS"),
            ([self.row(depth=True)], "ROW_CLASS"),
            ([self.row("p", mime=tree_plan.FOLDER_MIME), self.row("c", parent="p", depth=3)], "PARENT_DEPTH_OR_KIND"),
        ]
        for rows, error in cases:
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                tree_plan.compile_plan(source(rows), "x")

    def test_rejects_bad_scope_hash_count_and_alias(self):
        for patch, error in [
            ({"scope": "unbounded"}, "SOURCE_SCOPE"),
            ({"plan_sha256": "not-a-hash"}, "SOURCE_PLAN_HASH"),
            ({"observed_items": 1}, "ITEM_COUNT"),
        ]:
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                tree_plan.compile_plan(source([]) | patch, "x")
        with self.assertRaisesRegex(ValueError, "DESTINATION_ALIAS"):
            tree_plan.compile_plan(source([]), "../x")

    def test_rejects_oversized_item_count(self):
        with self.assertRaisesRegex(ValueError, "ITEM_LIMIT"):
            tree_plan.compile_plan(source([self.row()] * 5001), "x")

    def test_rejects_duplicate_keys_and_nonfinite_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "source.json"
            for raw, error in [('{"schema":1,"schema":2}', "DUPLICATE_KEY"), ('{"x":NaN}', "NONFINITE")]:
                path.write_text(raw, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, error):
                    tree_plan.read_source(path)


if __name__ == "__main__":
    unittest.main()

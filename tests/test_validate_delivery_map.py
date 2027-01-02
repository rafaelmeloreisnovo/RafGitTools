import json
import shutil
import subprocess
import tempfile
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DeliveryMapValidatorTest(unittest.TestCase):
    def test_delivery_map_contract(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "validate_delivery_map.py")],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("development/delivery gate: PASS", result.stdout)


    def test_historical_map_cannot_promote_fabricated_execution(self):
        # Copy only the validator inputs into an isolated fixture, never modify
        # the working tree or original historical receipt.
        paths = [
            "scripts/validate_delivery_map.py",
            "configs/rafgittools-delivery-map.v1.json",
            "docs/RAFGITTOOLS_DEVELOPMENT_DELIVERY_MAP_V1.md",
            "docs/RELEASE_NOTES_NEXT.md",
            "docs/RESPONSIVE_LAYOUT_GATE_V1.md",
            "docs/architecture/RAFGITTOOLS_DRIVE_GITHUB_DELIVERY_ARCHITECTURE_V1.md",
            "contracts/drive-github-staging-receipt-v1.schema.json",
            "app/src/main/kotlin/com/rafgittools/ui/components/ResponsiveUtils.kt",
            "app/src/main/kotlin/com/rafgittools/bridge/DriveStagingGate.kt",
            "app/src/main/kotlin/com/rafgittools/ui/screens/home/HomeScreen.kt",
        ]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for rel in paths:
                dest = root / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / rel, dest)
            config = root / paths[1]
            original = json.loads(config.read_text(encoding="utf-8"))
            def run_case(data):
                config.write_text(json.dumps(data), encoding="utf-8")
                return subprocess.run([sys.executable, str(root / paths[0])],
                                      cwd=root, text=True, capture_output=True)
            self.assertEqual(0, run_case(original).returncode)
            for field, value in (("observed_main_sha", "invented"),
                                 ("observed_main_sha", "0" * 40),
                                 ("observed_at", "2026-02-30")):
                with self.subTest(field=field, value=value):
                    data = json.loads(json.dumps(original))
                    data[field] = value
                    self.assertNotEqual(0, run_case(data).returncode)
            for state in ("PASS", "PASS_SCOPED", "DEVICE_VERIFIED", "RELEASED"):
                with self.subTest(state=state):
                    data = json.loads(json.dumps(original))
                    data["gates"][5]["state"] = state
                    data["gates"][5]["evidence"] = ["fabricated"]
                    result = run_case(data)
                    self.assertNotEqual(0, result.returncode)
                    self.assertIn("unsupported V1 planning state", result.stdout)


if __name__ == "__main__":
    unittest.main()

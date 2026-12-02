"""Run existing S8 synthetic selftests in START's unittest discovery.

No provider credentials, live API, device or performance claim.
"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


QUEUE = (Path(__file__).resolve().parents[1] /
         "orchestration/raf_benchmark/areas/rafgittools/hardware_queue")
SCRIPTS = (
    "bit_workloads_selftest.py",
    "middleware_owner_selftest.py",
    "supabase_native_selftest.py",
    "receipt_delivery_selftest.py",
    "drive_outbox_selftest.py",
)


class HardwareQueueS8Tests(unittest.TestCase):
    def test_scoped_native_and_mock_provider_regression(self):
        for script in SCRIPTS:
            with self.subTest(script=script), tempfile.TemporaryDirectory() as tmp:
                env = {
                    "PATH": os.defpath if "PATH" not in os.environ else os.environ["PATH"],
                    "HOME": tmp,
                    "TMPDIR": tmp,
                    "LC_ALL": "C",
                    "PYTHONUNBUFFERED": "1",
                }
                result = subprocess.run(
                    [sys.executable, str(QUEUE / script)],
                    cwd=QUEUE, env=env, text=True, capture_output=True,
                    timeout=120, check=False,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("PASS_SCOPED", result.stdout)


if __name__ == "__main__":
    unittest.main()

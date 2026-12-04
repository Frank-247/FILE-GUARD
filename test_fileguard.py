import unittest
import tempfile
import subprocess
import sys
import json
import hashlib

from pathlib import Path

MAIN_SCRIPT = Path(__file__).with_name("main.py").resolve()


class TestFileGuardIntegration(unittest.TestCase):

    def test_first_run_creates_baseline(self):
        with tempfile.TemporaryDirectory()as temp_dir:

            test_folder = Path(temp_dir) / "samples_files"
            test_folder.mkdir()

            test_file = test_folder / "test.txt"
            test_file.write_text("hello", encoding="utf-8")

            result = subprocess.run(
                [sys.executable, str(MAIN_SCRIPT)],
                cwd=temp_dir,
                capture_output=True,
                text=True
            )

            self.assertEqual(result.returncode, 0, msg=result.stderr)

            baseline_path = Path(temp_dir) / "baseline.json"

            self.assertTrue(baseline_path.exists())

            with open(baseline_path, "r") as json_file:
                baseline = json.load(json_file)
                

            expected_hash = hashlib.sha256(b"hello").hexdigest()

            self.assertEqual(
            baseline["samples_files\\test.txt"],
            expected_hash
            )


if __name__ == "__main__":
    unittest.main()
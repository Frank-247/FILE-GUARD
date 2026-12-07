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
        with tempfile.TemporaryDirectory() as temp_dir:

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
                print(baseline.keys())

            expected_hash = hashlib.sha256(b"hello").hexdigest()

            self.assertEqual(
                baseline["samples_files\\test.txt"],
                expected_hash
            )

    def test_modified_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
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
            self.assertEqual(result.returncode, 0)

            baseline_path = Path(temp_dir) / "baseline.json"
            self.assertTrue(baseline_path.exists())

            # Modify the file
            test_file.write_text("hellow_world", encoding="utf-8")

            second_result = subprocess.run(
                [sys.executable, str(MAIN_SCRIPT)],
                cwd=temp_dir,
                capture_output=True,
                text=True
            )
            self.assertEqual(second_result.returncode, 0)
            self.assertIn("MODIFIED:", second_result.stdout)
    def test_added_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            test_folder = Path(temp_dir)/"samples_files"
            test_folder.mkdir()

            test_file = test_folder/"original.txt"
            test_file.write_text("original content", encoding="utf-8")
            
            
            result = subprocess.run(
                [sys.executable, str(MAIN_SCRIPT)],
                cwd=temp_dir,
                capture_output=True,
                text=True)
            self.assertEqual(result.returncode, 0)

            baseline_path = Path(temp_dir)/"baseline.json"
            self.assertTrue(baseline_path.exists())

            new_file = test_folder/"new_file.txt"
            new_file.write_text("this is a newly added file", encoding="utf-8")

            result = subprocess.run(
                [sys.executable, str(MAIN_SCRIPT)],
                cwd=temp_dir,
                capture_output=True,
                text=True)
            self.assertEqual(result.returncode, 0)
            self.assertIn("new_file.txt", result.stdout)
            self.assertIn("ADDED", result.stdout)

if __name__ == "__main__":
    unittest.main()
     
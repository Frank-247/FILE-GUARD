import unittest
import tempfile
import subprocess
import sys
import json
import hashlib
from pathlib import Path

# Path to the main script
MAIN_SCRIPT = Path(__file__).with_name("main.py").resolve()


class TestFileGuardIntegration(unittest.TestCase):

    def test_first_run_creates_baseline(self):
        """Test that the first run creates a baseline file."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create a test folder and file
            test_folder = Path(temp_dir) / "samples_files"
            test_folder.mkdir()
            test_file = test_folder / "test.txt"
            test_file.write_text("hello", encoding="utf-8")

            # Run the main script
            result = subprocess.run(
                [sys.executable, str(MAIN_SCRIPT), str(test_folder)],
                cwd=temp_dir,
                capture_output=True,
                text=True
            )

            # Assert the script ran successfully
            self.assertEqual(result.returncode, 0, msg=result.stderr)

            # Check that the baseline file was created
            baseline_path = Path(temp_dir) / "baseline.json"
            self.assertTrue(baseline_path.exists())

            # Verify the baseline contains the correct hash
            with open(baseline_path, "r") as json_file:
                baseline = json.load(json_file)

            expected_hash = hashlib.sha256(b"hello").hexdigest()
            self.assertEqual(
                baseline[str(test_file)],
                expected_hash
            )

    def test_modified_file(self):
        """Test that the tool detects a modified file."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create a test folder and file
            test_folder = Path(temp_dir) / "samples_files"
            test_folder.mkdir()
            test_file = test_folder / "test.txt"
            test_file.write_text("hello", encoding="utf-8")

            # Run the main script to create the baseline
            subprocess.run(
                [sys.executable, str(MAIN_SCRIPT), str(test_folder)],
                cwd=temp_dir,
                capture_output=True,
                text=True
            )

            # Modify the file
            test_file.write_text("hellow_world", encoding="utf-8")

            # Run the main script again to detect the modification
            result = subprocess.run(
                [sys.executable, str(MAIN_SCRIPT), str(test_folder)],
                cwd=temp_dir,
                capture_output=True,
                text=True
            )

            # Assert the script ran successfully
            self.assertEqual(result.returncode, 0)

            # Check that the output contains "MODIFIED"
            self.assertIn("MODIFIED:", result.stdout)

    def test_added_files(self):
        """Test that the tool detects newly added files."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create a test folder and file
            test_folder = Path(temp_dir) / "samples_files"
            test_folder.mkdir()
            test_file = test_folder / "original.txt"
            test_file.write_text("original content", encoding="utf-8")

            # Run the main script to create the baseline
            subprocess.run(
                [sys.executable, str(MAIN_SCRIPT), str(test_folder)],
                cwd=temp_dir,
                capture_output=True,
                text=True
            )

            # Add a new file
            new_file = test_folder / "new_file.txt"
            new_file.write_text("this is a newly added file", encoding="utf-8")

            # Run the main script again to detect the new file
            result = subprocess.run(
                [sys.executable, str(MAIN_SCRIPT), str(test_folder)],
                cwd=temp_dir,
                capture_output=True,
                text=True
            )

            # Assert the script ran successfully
            self.assertEqual(result.returncode, 0)

            # Check that the output contains "ADDED"
            self.assertIn("new_file.txt", result.stdout)
            self.assertIn("ADDED", result.stdout)

    def test_deleted_files(self):
        """Test that the tool detects deleted files."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create a test folder and file
            test_folder = Path(temp_dir) / "samples_files"
            test_folder.mkdir()
            test_file = test_folder / "to_be_deleted.txt"
            test_file.write_text("this file will be deleted", encoding="utf-8")

            # Run the main script to create the baseline
            subprocess.run(
                [sys.executable, str(MAIN_SCRIPT), str(test_folder)],
                cwd=temp_dir,
                capture_output=True,
                text=True
            )

            # Delete the file
            test_file.unlink()

            # Run the main script again to detect the deletion
            result = subprocess.run(
                [sys.executable, str(MAIN_SCRIPT), str(test_folder)],
                cwd=temp_dir,
                capture_output=True,
                text=True
            )

            # Assert the script ran successfully
            self.assertEqual(result.returncode, 0)

            # Check that the output contains "DELETED"
            self.assertIn("DELETED:", result.stdout)
            self.assertIn("to_be_deleted.txt", result.stdout)


if __name__ == "__main__":
    unittest.main()
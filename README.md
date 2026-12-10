FileGuard – File Integrity Checker

FileGuard is a Python-based file integrity monitoring tool that scans directories, calculates SHA-256 cryptographic hashes for files, and detects changes between scans.

The application maintains a baseline of file fingerprints in a JSON file and uses it to identify changes made to files over time.

Features

- Recursive Directory Scanning: Scans a specified directory and its subdirectories to discover files.
- SHA-256 Hashing: Calculates unique cryptographic fingerprints for files using Python's "hashlib" module.
- Chunk-Based File Reading: Reads files in chunks during hash calculation to avoid loading entire files into memory.
- Baseline Storage: Stores file fingerprints and related information in a JSON file ("baseline.json").
- Change Detection: Compares current file fingerprints against the previously stored baseline to identify:
  - Added files
  - Modified files
  - Deleted files
  - Unchanged files
- Command-Line Reporting: Displays human-readable reports of detected changes directly in the terminal.
- JSON Storage: Maintains an updated JSON baseline for subsequent scans.
- Error Handling: Handles potential file access and directory scanning errors.

How It Works

1. FileGuard scans the target directory and discovers available files.
2. It calculates the SHA-256 hash of each discovered file.
3. The file fingerprints are stored in a JSON baseline.
4. On subsequent scans, the application compares current fingerprints against the previous baseline.
5. Files are classified as added, modified, deleted, or unchanged.
6. The latest fingerprints replace the previous baseline for future comparisons.
7. To scan a folder and create or update the baseline, run the following command in your command line:
python [main.py] <file-path>

Technologies Used

- Python
- pathlib
- hashlib
- json
- argparse

Project Purpose

This project was built to explore file-system operations, cryptographic hashing, data persistence, and change detection using Python.

It demonstrates how file integrity monitoring works by maintaining and comparing file fingerprints over time.

Limitations

FileGuard detects file changes but does not prevent modifications, restore deleted files, or guarantee protection against tampering with its own baseline.

improvements:
- Automated unit and integration tests.
- Improved reporting and logging.
- Additional configuration options.

Future Improvements:
 More robust baseline protection.
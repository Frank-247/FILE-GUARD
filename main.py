from pathlib import Path
import hashlib
import json
import argparse

# Function to calculate the hash of a file
def calculate_file_hash(file_path):
    hash_object = hashlib.sha256()
    with open(file_path, "rb") as file:
        while True:
            chunk = file.read(4096)
            if not chunk:
                break
            hash_object.update(chunk)
    return hash_object.hexdigest()

# Function to scan a folder or file and compare with the baseline
def scan_path(path, baseline_path):
    files = []
    new_scan = {}

    # Check if the path exists
    target = Path(path)
    if not target.exists():
        raise FileNotFoundError(f"Path not found: {path}")

    # Check if a baseline already exists
    baseline_exists = baseline_path.exists()
    if baseline_exists:
        with open(baseline_path, "r") as json_file:
            baseline = json.load(json_file)
    else:
        baseline = {}

    # Scan the path
    scan_complete = True
    try:
        if target.is_file():
            # If it's a single file, calculate its hash
            hash_file = calculate_file_hash(target)
            new_scan[str(target)] = hash_file
            print("File:", target.name)
            print("SHA-256:", hash_file)
            size = target.stat().st_size
            files.append({"name": target.name, "size": size})
        elif target.is_dir():
            # If it's a folder, scan all files recursively
            for item in target.rglob("*"):
                if item.is_file():
                    try:
                        hash_file = calculate_file_hash(item)
                        new_scan[str(item)] = hash_file
                        print("File:", item.name)
                        print("SHA-256:", hash_file)
                        size = item.stat().st_size
                        files.append({"name": item.name, "size": size})
                    except OSError as error:
                        scan_complete = False
                        print(f"Could not scan {item}: {error}")
                elif item.is_dir():
                    print("Folder:", item.name)
        else:
            print(f"Unsupported path type: {path}")
            scan_complete = False
        print(files)
    except OSError as error:
        scan_complete = False
        print(f"Filesystem error: {error}")

    # Compare the current scan with the baseline if the scan was successful
    if scan_complete:
        if not baseline_exists:
            print("First scan: Creating original baseline.")
        else:
            print("\n--- FILEGUARD REPORT---")
            for file_path, new_hash in new_scan.items():
                if file_path not in baseline:
                    print("ADDED:", file_path)
                elif new_hash != baseline[file_path]:
                    print("MODIFIED:", file_path)
                else:
                    print("UNCHANGED:", file_path)
            for file_path in baseline:
                if file_path not in new_scan:
                    print("DELETED:", file_path)

        # Save the new scan as the updated baseline
        with open(baseline_path, "w") as json_file:
            json.dump(new_scan, json_file, indent=4)
        print("\nBaseline updated successfully!")
    else:
        print("\nScan incomplete. Previous baseline was preserved.")

    print("\nCurrent scan:")
    print(new_scan)

# Main function to handle CLI arguments
def main():
    parser = argparse.ArgumentParser(description="FileGuard: File Integrity Monitoring Tool")
    parser.add_argument(
        "path",
        type=str,
        help="Path to the file or folder to scan (e.g., 'samples_files' or 'file.txt')"
    )
    parser.add_argument(
        "--baseline",
        type=str,
        default="baseline.json",
        help="Path to the baseline file (default: 'baseline.json')"
    )
    args = parser.parse_args()

    path = args.path
    baseline_path = Path(args.baseline)

    try:
        scan_path(path, baseline_path)
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
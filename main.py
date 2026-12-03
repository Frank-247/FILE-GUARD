from pathlib import Path
import hashlib
import json

folder = Path("samples_files")
files = []

# CHANGED 1: Locate the permanent baseline file
baseline_path = Path("baseline.json")

# NEW: Check whether an old baseline already exists
baseline_exists = baseline_path.exists()

# NEW: Load the old fingerprints if they exist
if baseline_exists:
    with open(baseline_path, "r") as json_file:
        baseline = json.load(json_file)
else:
    baseline = {}

# NEW: Create a separate dictionary for this scan
new_scan = {}

print(folder.exists())
print(folder.is_dir())

error = {"ERROR": [], "WARNING": [], "INFO": []}

# NEW: Track whether the scan completed successfully
scan_complete = True

try:
    if not folder.exists():
        raise FileNotFoundError(f"Folder not found: {folder}")

    for item in folder.rglob("*"):

        if item.is_file():

            try:
                hash_object = hashlib.sha256()

                with open(item, "rb") as file:

                    while True:
                        chunk = file.read(4096)

                        if not chunk:
                            break

                        hash_object.update(chunk)

                hash_file = hash_object.hexdigest()

                # CHANGED 2: Store fingerprints in new_scan
                # instead of baseline
                new_scan[str(item)] = hash_file

                print("File:", item.name)
                print("SHA-256:", hash_file)

                size = item.stat().st_size
                file_info = {"name": item.name, "size": size}
                files.append(file_info)

            except OSError as error:
                scan_complete = False
                print(f"Could not scan {item}: {error}")

        elif item.is_dir():
            print("Folder:", item.name)

    print(files)

except OSError as error:
    scan_complete = False
    print(f"Filesystem error: {error}")


# NEW 3: Only compare if the scan completed successfully
if scan_complete:

    # FIRST RUN: No previous baseline exists
    if not baseline_exists:

        print("First scan: Creating original baseline.")

    else:

        # NEW 4: Compare the old baseline with the new scan
        print("\n--- FILEGUARD REPORT---")

        # Check for added, modified and unchanged files
        for file_path, new_hash in new_scan.items():

            if file_path not in baseline:
                print("ADDED:", file_path)

            elif new_hash != baseline[file_path]:
                print("MODIFIED:", file_path)

            else:
                print("UNCHANGED:", file_path)

        # Check for deleted files
        for file_path in baseline:

            if file_path not in new_scan:
                print("DELETED:", file_path)

    # NEW 5: Save the latest scan as the new baseline
    # This happens AFTER comparison
    with open(baseline_path, "w") as json_file:
        json.dump(new_scan, json_file, indent=4)

    print("\nBaseline updated successfully!")

else:
    print("\nScan incomplete. Previous baseline was preserved.")

print("\nCurrent scan:")
print(new_scan)
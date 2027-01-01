import hashlib
import json
import os
from datetime import datetime

BASELINE_FILE = "baseline.json"


def calculate_hash(filepath: str) -> str:
    """Calculate the SHA-256 hash of a file."""
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def scan_directory(target_dir: str) -> dict:
    """Return a dict mapping each file path to its SHA-256 hash."""
    hashes = {}
    for root, _, files in os.walk(target_dir):
        for name in files:
            filepath = os.path.join(root, name)
            try:
                hashes[filepath] = calculate_hash(filepath)
            except (PermissionError, FileNotFoundError):
                pass
    return hashes


def create_baseline(target_dir: str) -> None:
    """Save initial file hashes to baseline.json."""
    hashes = scan_directory(target_dir)
    with open(BASELINE_FILE, "w", encoding="utf-8") as f:
        json.dump(hashes, f, indent=4)
    print(f"[+] Baseline created for '{target_dir}' ({len(hashes)} files).")
    print(f"[+] Saved to '{BASELINE_FILE}'.")


def verify_integrity(target_dir: str) -> None:
    """Compare current files against baseline.json and report changes."""
    if not os.path.exists(BASELINE_FILE):
        print(f"[!] No baseline found. Run option 1 first to create '{BASELINE_FILE}'.")
        return

    with open(BASELINE_FILE, "r", encoding="utf-8") as f:
        baseline = json.load(f)

    current = scan_directory(target_dir)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n--- Integrity Check @ {timestamp} ---")

    changes_found = False

    # Check modified or deleted files
    for path, old_hash in baseline.items():
        if path not in current:
            print(f"[DELETED]  {path}")
            changes_found = True
        elif current[path] != old_hash:
            print(f"[MODIFIED] {path}")
            changes_found = True

    # Check newly added files
    for path in current:
        if path not in baseline:
            print(f"[ADDED]    {path}")
            changes_found = True

    if not changes_found:
        print("[OK] All files match the baseline. No tampering detected.")


def main():
    print("=== File Integrity Monitor (SHA-256) ===")
    print("1. Create new baseline")
    print("2. Verify folder integrity")
    choice = input("Select an option (1 or 2): ").strip()

    target_dir = input("Enter folder path to monitor (e.g., ./test_folder): ").strip()
    if not os.path.isdir(target_dir):
        print(f"[!] Folder not found: {target_dir}")
        return

    if choice == "1":
        create_baseline(target_dir)
    elif choice == "2":
        verify_integrity(target_dir)
    else:
        print("[!] Invalid option. Choose 1 or 2.")


if __name__ == "__main__":
    main()              # Project overview and setup instructions

#!/usr/bin/env python3
"""Lightweight File Integrity Monitor (FIM) using SHA-256."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

DEFAULT_IGNORE_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    ".venv",
    "venv",
    "node_modules",
    ".pytest_cache",
    ".mypy_cache",
}


def sha256_file(file_path: Path, chunk_size: int = 65536) -> str:
    digest = hashlib.sha256()
    with file_path.open("rb") as handle:
        while True:
            chunk = handle.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def scan_directory(target_dir: Path, ignore_dirs: set[str]) -> Dict[str, Dict[str, Any]]:
    records: Dict[str, Dict[str, Any]] = {}
    root = target_dir.resolve()
    for current_root, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in ignore_dirs]
        current_path = Path(current_root)
        for filename in sorted(filenames):
            file_path = current_path / filename
            if file_path.is_symlink() or not file_path.is_file():
                continue
            rel_key = file_path.relative_to(root).as_posix()
            try:
                stat = file_path.stat()
                file_hash = sha256_file(file_path)
            except OSError as exc:
                print(f"Warning: skipped unreadable file {rel_key}: {exc}", file=sys.stderr)
                continue
            records[rel_key] = {
                "sha256": file_hash,
                "size": stat.st_size,
                "mtime": stat.st_mtime,
            }
    return records


def cmd_init(args: argparse.Namespace) -> int:
    target_dir = Path(args.dir)
    if not target_dir.exists() or not target_dir.is_dir():
        print(f"Error: target directory not found: {target_dir}", file=sys.stderr)
        return 1

    baseline_path = Path(args.baseline)
    try:
        baseline_path.parent.mkdir(parents=True, exist_ok=True)
        files = scan_directory(target_dir, DEFAULT_IGNORE_DIRS)
        payload = {
            "created_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
            "target_dir": str(target_dir.resolve()),
            "files": files,
        }
        baseline_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    except OSError as exc:
        print(f"Error: failed to write baseline file: {exc}", file=sys.stderr)
        return 1

    print(f"Baseline created: {baseline_path} ({len(files)} files indexed)")
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    target_dir = Path(args.dir)
    baseline_path = Path(args.baseline)

    if not target_dir.exists() or not target_dir.is_dir():
        print(f"Error: target directory not found: {target_dir}", file=sys.stderr)
        return 1
    if not baseline_path.exists() or not baseline_path.is_file():
        print(f"Error: baseline file not found: {baseline_path}", file=sys.stderr)
        return 1

    try:
        baseline_data = json.loads(baseline_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Error: failed to read baseline file: {exc}", file=sys.stderr)
        return 1

    expected_files: Dict[str, Dict[str, Any]] = baseline_data.get("files", {})
    current_files = scan_directory(target_dir, DEFAULT_IGNORE_DIRS)

    modified = []
    added = []
    deleted = []

    for rel_path, old_meta in expected_files.items():
        if rel_path not in current_files:
            deleted.append(rel_path)
        elif current_files[rel_path]["sha256"] != old_meta.get("sha256"):
            modified.append(rel_path)

    for rel_path in current_files:
        if rel_path not in expected_files:
            added.append(rel_path)

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    if args.json:
        report = {
            "timestamp_utc": timestamp,
            "target_dir": str(target_dir.resolve()),
            "modified": sorted(modified),
            "added": sorted(added),
            "deleted": sorted(deleted),
            "is_clean": not (modified or added or deleted),
        }
        print(json.dumps(report, indent=2))
    else:
        print(f"--- Integrity Check @ {timestamp} ---")
        for path in sorted(modified):
            print(f"[MODIFIED] {path}")
        for path in sorted(added):
            print(f"[ADDED]    {path}")
        for path in sorted(deleted):
            print(f"[DELETED]  {path}")
        if not (modified or added or deleted):
            print("[OK] No changes detected.")

    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="File Integrity Monitor (SHA-256)")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init", help="Create a baseline snapshot")
    init_parser.add_argument("--dir", required=True, help="Directory to monitor")
    init_parser.add_argument("--baseline", default="baseline.json", help="Output baseline JSON path")
    init_parser.set_defaults(func=cmd_init)

    verify_parser = subparsers.add_parser("verify", help="Verify directory against baseline")
    verify_parser.add_argument("--dir", required=True, help="Directory to monitor")
    verify_parser.add_argument("--baseline", default="baseline.json", help="Baseline JSON path")
    verify_parser.add_argument("--json", action="store_true", help="Output result as JSON")
    verify_parser.set_defaults(func=cmd_verify)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_IGNORE = {".git", "__pycache__", ".pytest_cache", ".venv", "venv"}


def hash_file(file_path: Path, chunk_size: int = 65536) -> str:
    digest = hashlib.sha256()
    with file_path.open("rb") as handle:
        while True:
            chunk = handle.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def scan_directory(target_dir: Path, baseline_path: Path, ignore: set[str]) -> dict[str, dict]:
    records: dict[str, dict] = {}
    baseline_resolved = baseline_path.resolve()

    for root, dirs, files in os.walk(target_dir):
        dirs[:] = [d for d in dirs if d not in ignore]
        root_path = Path(root)

        for name in sorted(files):
            file_path = root_path / name
            if name in ignore or file_path.resolve() == baseline_resolved:
                continue
            try:
                stat = file_path.stat()
                rel_key = file_path.relative_to(target_dir).as_posix()
                records[rel_key] = {
                    "sha256": hash_file(file_path),
                    "size": stat.st_size,
                    "mtime": stat.st_mtime,
                }
            except (OSError, PermissionError) as exc:
                print(f"[SKIP] {file_path} ({exc})", file=sys.stderr)

    return records


def cmd_init(target_dir: Path, baseline_path: Path, ignore: set[str]) -> int:
    if not target_dir.is_dir():
        print(f"Error: target directory not found: {target_dir}", file=sys.stderr)
        return 2

    records = scan_directory(target_dir, baseline_path, ignore)
    baseline_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "target": str(target_dir.resolve()),
        "files": records,
    }
    baseline_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Baseline saved to {baseline_path} ({len(records)} files).")
    return 0


def cmd_verify(target_dir: Path, baseline_path: Path, ignore: set[str], as_json: bool) -> int:
    if not baseline_path.is_file():
        print(f"Error: baseline file not found: {baseline_path}", file=sys.stderr)
        return 2
    if not target_dir.is_dir():
        print(f"Error: target directory not found: {target_dir}", file=sys.stderr)
        return 2

    saved = json.loads(baseline_path.read_text(encoding="utf-8"))
    expected: dict[str, dict] = saved.get("files", {})
    current = scan_directory(target_dir, baseline_path, ignore)

    added = sorted(set(current) - set(expected))
    deleted = sorted(set(expected) - set(current))
    modified = sorted(
        path
        for path in (set(current) & set(expected))
        if current[path]["sha256"] != expected[path]["sha256"]
    )

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    changed = bool(added or deleted or modified)

    if as_json:
        print(
            json.dumps(
                {
                    "timestamp": timestamp,
                    "ok": not changed,
                    "modified": modified,
                    "added": added,
                    "deleted": deleted,
                },
                indent=2,
            )
        )
    else:
        print(f"--- Integrity Check @ {timestamp} ---")
        for path in modified:
            print(f"[MODIFIED] {path}")
        for path in added:
            print(f"[ADDED]    {path}")
        for path in deleted:
            print(f"[DELETED]  {path}")
        if not changed:
            print("[OK] No changes detected.")

    return 1 if changed else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SHA-256 File Integrity Monitor")
    parser.add_argument("--ignore", nargs="*", default=[], help="Extra directory/file names to skip")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_p = subparsers.add_parser("init", help="Create a baseline snapshot")
    init_p.add_argument("--dir", required=True, type=Path, help="Target directory to scan")
    init_p.add_argument("--baseline", default=Path("baseline.json"), type=Path, help="Baseline JSON path")

    verify_p = subparsers.add_parser("verify", help="Verify directory against baseline")
    verify_p.add_argument("--dir", required=True, type=Path, help="Target directory to check")
    verify_p.add_argument("--baseline", default=Path("baseline.json"), type=Path, help="Baseline JSON path")
    verify_p.add_argument("--json", action="store_true", help="Output result as JSON")

    return parser


def main() -> int:
    args = build_parser().parse_args()
    ignore = set(DEFAULT_IGNORE) | set(args.ignore)

    if args.command == "init":
        return cmd_init(args.dir, args.baseline, ignore)
    if args.command == "verify":
        return cmd_verify(args.dir, args.baseline, ignore, args.json)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())     # Project overview and setup instructions

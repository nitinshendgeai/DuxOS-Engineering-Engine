"""Command-line interface for the DuxOS Engineering Engine."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .indexer import compare_scan, index_path, load_index, save_index
from .scanner import scan_repository


def _default_index_dir() -> Path:
    return Path.cwd() / ".duxos-engine" / "index"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="duxos", description="Local-first DuxOS repository intelligence")
    parser.add_argument("--version", action="version", version="duxos-engine 0.1.0")
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan = subparsers.add_parser("scan", help="Scan a repository and create/update its local index")
    scan.add_argument("--app", required=True, help="Application identifier, e.g. society")
    scan.add_argument("--root", required=True, help="Path to the local application repository")
    scan.add_argument("--index-dir", type=Path, default=_default_index_dir())

    status = subparsers.add_parser("status", help="Compare the current repository with its saved index")
    status.add_argument("--app", required=True)
    status.add_argument("--root", type=Path, help="Override the repository root saved in the index")
    status.add_argument("--index-dir", type=Path, default=_default_index_dir())

    inspect = subparsers.add_parser("inspect", help="Show the saved repository index summary")
    inspect.add_argument("--app", required=True)
    inspect.add_argument("--index-dir", type=Path, default=_default_index_dir())

    return parser


def main() -> None:
    args = build_parser().parse_args()

    if args.command == "scan":
        result = scan_repository(args.app, args.root)
        previous = None
        try:
            previous = load_index(args.index_dir, args.app)
        except FileNotFoundError:
            pass
        changes = compare_scan(result, previous) if previous else None
        destination = save_index(result, args.index_dir)
        print(json.dumps({
            "status": "scanned",
            "app": result.app,
            "root": result.root,
            "file_count": len(result.files),
            "stacks": result.stacks,
            "excluded_count": result.excluded_count,
            "oversized_count": result.oversized_count,
            "changes_since_previous_scan": changes,
            "index_path": str(destination),
        }, indent=2))
        return

    if args.command == "status":
        previous = load_index(args.index_dir, args.app)
        root = args.root or Path(previous["root"])
        current = scan_repository(args.app, root)
        changes = compare_scan(current, previous)
        print(json.dumps({
            "app": args.app,
            "root": current.root,
            "change_counts": {key: len(value) for key, value in changes.items()},
            "changes": changes,
        }, indent=2))
        return

    if args.command == "inspect":
        payload = load_index(args.index_dir, args.app)
        print(json.dumps({
            "app": payload["app"],
            "root": payload["root"],
            "scanned_at": payload["scanned_at"],
            "stacks": payload["stacks"],
            "file_count": len(payload["files"]),
            "excluded_count": payload["excluded_count"],
            "oversized_count": payload["oversized_count"],
            "index_path": str(index_path(args.index_dir, args.app)),
        }, indent=2))

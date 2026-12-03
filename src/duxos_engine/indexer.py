"""Local JSON index persistence and change comparison."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import ScanResult

INDEX_SCHEMA_VERSION = 1


def index_path(index_dir: str | Path, app: str) -> Path:
    return Path(index_dir).expanduser() / f"{app}.json"


def save_index(result: ScanResult, index_dir: str | Path) -> Path:
    destination = index_path(index_dir, result.app)
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": INDEX_SCHEMA_VERSION,
        **result.to_dict(),
    }
    temporary = destination.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(destination)
    return destination


def load_index(index_dir: str | Path, app: str) -> dict[str, Any]:
    source = index_path(index_dir, app)
    if not source.is_file():
        raise FileNotFoundError(f"No index for '{app}'. Run: duxos scan --app {app} --root PATH")
    payload = json.loads(source.read_text(encoding="utf-8"))
    if payload.get("schema_version") != INDEX_SCHEMA_VERSION:
        raise ValueError("Unsupported index schema version; rescan with this framework version.")
    return payload


def compare_scan(current: ScanResult, previous: dict[str, Any]) -> dict[str, list[str]]:
    old = {item["path"]: item["sha256"] for item in previous.get("files", [])}
    new = {item.path: item.sha256 for item in current.files}
    added = sorted(new.keys() - old.keys())
    deleted = sorted(old.keys() - new.keys())
    modified = sorted(path for path in old.keys() & new.keys() if old[path] != new[path])
    unchanged = sorted(path for path in old.keys() & new.keys() if old[path] == new[path])
    return {
        "added": added,
        "modified": modified,
        "deleted": deleted,
        "unchanged": unchanged,
    }

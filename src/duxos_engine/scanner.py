"""Safe, deterministic repository scanner.

The scanner records metadata and hashes only. It never executes project code and
never follows symbolic links. Secret-like files are excluded before opening.
"""

from __future__ import annotations

import fnmatch
import hashlib
import os
from datetime import datetime, timezone
from pathlib import Path

from .models import FileRecord, ScanResult

EXCLUDED_DIRS = {
    ".git", ".hg", ".svn", ".idea", ".vscode",
    "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    ".dart_tool", ".flutter-plugins", ".gradle",
    "node_modules", "vendor", "dist", "build", "coverage",
    ".next", ".nuxt", ".venv", "venv", "env",
    "Pods", "DerivedData", "target", "secrets", "secret", "credentials", "private",
      ".next", ".nuxt", ".venv", "venv", "env",
    "test_venv", "virtualenv", ".virtualenv",
}

EXCLUDED_FILE_PATTERNS = (
    ".env", ".env.*", "*.pem", "*.key", "*.p12", "*.pfx",
    "*.jks", "*.keystore", "id_rsa", "id_ed25519",
    "*credentials*", "*secret*", "*secrets*", "*token*",
    "*.tfstate", "*.tfstate.backup",
)

DEFAULT_MAX_FILE_BYTES = 10 * 1024 * 1024


def _is_excluded_file(name: str) -> bool:
    lowered = name.lower()
    return any(fnmatch.fnmatch(lowered, pattern) for pattern in EXCLUDED_FILE_PATTERNS)

def _is_excluded_directory(candidate: Path, root_path: Path, dirname: str) -> bool:
    """Identify generated, sensitive, and duplicated repository directories."""
    if dirname in EXCLUDED_DIRS or candidate.is_symlink():
        return True

    relative_parts = candidate.relative_to(root_path).parts

    # Claude Code worktrees are separate copies of the application.
    if len(relative_parts) >= 2 and relative_parts[-2:] == (
        ".claude", "worktrees"
    ):
        return True

    # Detect virtual environments even when their directory names are custom.
    if (candidate / "pyvenv.cfg").is_file():
        return True

    return False


def _is_excluded_repository_file(file_path: Path, root_path: Path) -> bool:
    """Exclude secret-like files and local Claude settings."""
    if _is_excluded_file(file_path.name):
        return True

    relative_parts = file_path.relative_to(root_path).parts

    if len(relative_parts) >= 2 and relative_parts[-2:] == (
        ".claude", "settings.local.json"
    ):
        return True

    return False


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def scan_repository(
    app: str,
    root: str | Path,
    max_file_bytes: int = DEFAULT_MAX_FILE_BYTES,
) -> ScanResult:
    if not app or any(char in app for char in "/\\"):
        raise ValueError("app must be a non-empty identifier without path separators")

    root_path = Path(root).expanduser().resolve(strict=True)
    if not root_path.is_dir():
        raise NotADirectoryError(f"Repository root is not a directory: {root_path}")

    records: list[FileRecord] = []
    excluded_count = 0
    oversized_count = 0

    for current, dirnames, filenames in os.walk(root_path, topdown=True, followlinks=False):
        current_path = Path(current)
        kept_dirs = []
        for dirname in sorted(dirnames):
            candidate = current_path / dirname
            if _is_excluded_directory(candidate, root_path, dirname):
                excluded_count += 1
            else:
                kept_dirs.append(dirname)
        dirnames[:] = kept_dirs

        for filename in sorted(filenames):
            file_path = current_path / filename
            if file_path.is_symlink() or _is_excluded_repository_file(
                    file_path, root_path
                ):
                excluded_count += 1
                continue

            try:
                stat = file_path.stat(follow_symlinks=False)
                if not file_path.is_file():
                    continue
                if stat.st_size > max_file_bytes:
                    oversized_count += 1
                    continue
                relative = file_path.relative_to(root_path).as_posix()
                records.append(
                    FileRecord(
                        path=relative,
                        size_bytes=stat.st_size,
                        mtime_ns=stat.st_mtime_ns,
                        sha256=_sha256(file_path),
                        suffix=file_path.suffix.lower(),
                    )
                )
            except (OSError, PermissionError):
                # Unreadable files are skipped; a single permission issue must
                # not abort indexing of the rest of the repository.
                excluded_count += 1

    records.sort(key=lambda item: item.path)
    stacks = detect_stacks({record.path for record in records})

    return ScanResult(
        app=app,
        root=str(root_path),
        scanned_at=datetime.now(timezone.utc).isoformat(),
        stacks=stacks,
        files=records,
        excluded_count=excluded_count,
        oversized_count=oversized_count,
    )


def detect_stacks(paths: set[str]) -> list[str]:
    """Infer technology hints from filenames only; no source content is parsed."""
    names = {Path(item).name.lower() for item in paths}
    suffixes = {Path(item).suffix.lower() for item in paths}
    stacks: set[str] = set()

    if names & {"pyproject.toml", "requirements.txt", "requirements.in", "setup.py"} or ".py" in suffixes:
        stacks.add("python")
    if "pubspec.yaml" in names or any(item.startswith("lib/") and item.endswith(".dart") for item in paths):
        stacks.add("flutter/dart")
    if "package.json" in names or "pnpm-lock.yaml" in names or "yarn.lock" in names:
        stacks.add("nodejs")
    if "tsconfig.json" in names or ".ts" in suffixes or ".tsx" in suffixes:
        stacks.add("typescript")
    if names & {"vite.config.js", "vite.config.ts", "next.config.js", "next.config.ts"}:
        stacks.add("react-or-modern-frontend")
    if ".sql" in suffixes or "alembic.ini" in names or "schema.prisma" in names:
        stacks.add("sql/database")
    if "dockerfile" in names or "compose.yaml" in names or "docker-compose.yml" in names:
        stacks.add("docker")
    if ".cs" in suffixes or ".sln" in suffixes or ".csproj" in suffixes:
        stacks.add("dotnet")

    return sorted(stacks)

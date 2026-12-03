"""Typed data structures used by repository scanning and indexing."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class FileRecord:
    path: str
    size_bytes: int
    mtime_ns: int
    sha256: str
    suffix: str

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "FileRecord":
        return cls(**value)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ScanResult:
    app: str
    root: str
    scanned_at: str
    stacks: list[str]
    files: list[FileRecord]
    excluded_count: int
    oversized_count: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "app": self.app,
            "root": self.root,
            "scanned_at": self.scanned_at,
            "stacks": self.stacks,
            "files": [record.to_dict() for record in self.files],
            "excluded_count": self.excluded_count,
            "oversized_count": self.oversized_count,
        }

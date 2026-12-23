from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path


class FileStatus(StrEnum):
    MODIFIED = "M"
    TYPE_CHANGED = "T"
    ADDED = "A"
    DELETED = "D"
    RENAMED = "R"
    COPIED = "C"


class ConflictKind(StrEnum):
    BOTH_DELETED = "DD"
    ADDED_BY_US = "AU"
    DELETED_BY_THEM = "UD"
    ADDED_BY_THEM = "UA"
    DELETED_BY_US = "DU"
    BOTH_ADDED = "AA"
    BOTH_MODIFIED = "UU"


@dataclass(frozen=True)
class NormalState:
    index: FileStatus | None
    working_tree: FileStatus | None


@dataclass(frozen=True)
class UntrackedState:
    pass


@dataclass(frozen=True)
class ConflictedState:
    kind: ConflictKind


type FileState = NormalState | UntrackedState | ConflictedState


@dataclass(frozen=True)
class GitFile:
    path: Path
    state: FileState
    original_path: Path | None = None

    @property
    def name(self) -> str:
        return self.path.name

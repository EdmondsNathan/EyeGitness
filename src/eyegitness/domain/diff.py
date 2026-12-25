from dataclasses import dataclass
from enum import Enum, StrEnum, auto

from eyegitness.domain.git_file import GitFile


class DiffMode(Enum):
    STAGED = auto()
    UNSTAGED = auto()


class DiffLineKind(StrEnum):
    ADDED = "+"
    REMOVED = "-"
    CONTEXT = " "


@dataclass(frozen=True)
class DiffLine:
    kind: DiffLineKind
    content: str
    has_newline: bool = True


@dataclass(frozen=True)
class FileSpan:
    start: int
    count: int


@dataclass(frozen=True)
class DiffHunk:
    old_span: FileSpan
    new_span: FileSpan
    header_text: str | None
    lines: tuple[DiffLine, ...]


@dataclass(frozen=True)
class TextDiff:
    file: GitFile
    hunks: tuple[DiffHunk, ...]


@dataclass(frozen=True)
class BinaryDiff:
    file: GitFile


type Diff = TextDiff | BinaryDiff

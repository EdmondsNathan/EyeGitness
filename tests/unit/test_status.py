from pathlib import Path

import pytest

from eyegitness.application.git import GitParseError
from eyegitness.application.git.commands.status import _parse_status
from eyegitness.domain import (
    ConflictedState,
    ConflictKind,
    FileStatus,
    GitFile,
    NormalState,
    UntrackedState,
)


def test_empty_output() -> None:
    assert _parse_status("") == ()


@pytest.mark.parametrize(
    ("xy", "index", "working_tree"),
    [
        (" M", None, FileStatus.MODIFIED),
        ("M ", FileStatus.MODIFIED, None),
        ("MM", FileStatus.MODIFIED, FileStatus.MODIFIED),
        ("A ", FileStatus.ADDED, None),
        ("AM", FileStatus.ADDED, FileStatus.MODIFIED),
        (" D", None, FileStatus.DELETED),
        ("D ", FileStatus.DELETED, None),
        (" T", None, FileStatus.TYPE_CHANGED),
        ("  ", None, None),
    ],
)
def test_normal_states(xy: str, index: FileStatus | None, working_tree: FileStatus | None) -> None:
    assert _parse_status(f"{xy} file.py\0") == (
        GitFile(path=Path("file.py"), state=NormalState(index, working_tree)),
    )


def test_untracked_file() -> None:
    assert _parse_status("?? file.txt\0") == (
        GitFile(path=Path("file.txt"), state=UntrackedState()),
    )


@pytest.mark.parametrize(
    "path", ["café/日本語.py", "new file.txt", " leading space.py", "line\nbreak.py"]
)
def test_preserves_path(path: str) -> None:
    assert _parse_status(f" M {path}\0") == (
        GitFile(path=Path(path), state=NormalState(None, FileStatus.MODIFIED)),
    )


def test_multiple_records_keep_order() -> None:
    assert _parse_status(" M a.py\0M  b.py\0?? c.py\0") == (
        GitFile(path=Path("a.py"), state=NormalState(None, FileStatus.MODIFIED)),
        GitFile(path=Path("b.py"), state=NormalState(FileStatus.MODIFIED, None)),
        GitFile(path=Path("c.py"), state=UntrackedState()),
    )


@pytest.mark.parametrize(
    ("xy", "index", "working_tree"),
    [
        ("R ", FileStatus.RENAMED, None),
        (" R", None, FileStatus.RENAMED),
        ("C ", FileStatus.COPIED, None),
        (" C", None, FileStatus.COPIED),
        ("RM", FileStatus.RENAMED, FileStatus.MODIFIED),
    ],
)
def test_rename_and_copy_consume_original_path(
    xy: str, index: FileStatus | None, working_tree: FileStatus | None
) -> None:
    assert _parse_status(f"{xy} new.py\0old.py\0") == (
        GitFile(
            path=Path("new.py"),
            state=NormalState(index, working_tree),
            original_path=Path("old.py"),
        ),
    )


def test_record_after_rename_still_parses() -> None:
    assert _parse_status("R  new.py\0old.py\0 M other.py\0") == (
        GitFile(
            path=Path("new.py"),
            state=NormalState(FileStatus.RENAMED, None),
            original_path=Path("old.py"),
        ),
        GitFile(path=Path("other.py"), state=NormalState(None, FileStatus.MODIFIED)),
    )


@pytest.mark.parametrize(
    ("xy", "kind"),
    [
        ("UU", ConflictKind.BOTH_MODIFIED),
        ("AA", ConflictKind.BOTH_ADDED),
        ("DD", ConflictKind.BOTH_DELETED),
        ("AU", ConflictKind.ADDED_BY_US),
        ("UA", ConflictKind.ADDED_BY_THEM),
        ("DU", ConflictKind.DELETED_BY_US),
        ("UD", ConflictKind.DELETED_BY_THEM),
    ],
)
def test_conflicted_states(xy: str, kind: ConflictKind) -> None:
    assert _parse_status(f"{xy} file.py\0") == (
        GitFile(path=Path("file.py"), state=ConflictedState(kind)),
    )


@pytest.mark.parametrize(
    "output",
    [
        "x\0",
        "M\0",
        "M  \0",
        "M xfile.py\0",
        "Z  file.py\0",
        "UM file.py\0",
        "!! target/\0",
        "?M file.py\0",
        "\0",
    ],
)
def test_malformed_output(output: str) -> None:
    with pytest.raises(GitParseError):
        _parse_status(output)


@pytest.mark.parametrize("output", [" M file.py", "R  new.py", "R  new.py\0old.py"])
def test_missing_nul_terminator(output: str) -> None:
    with pytest.raises(GitParseError, match="Missing NUL terminator"):
        _parse_status(output)


@pytest.mark.parametrize("output", ["R  new.py\0", "R  new.py\0\0", "C  new.py\0"])
def test_missing_original_path(output: str) -> None:
    with pytest.raises(GitParseError, match="Missing original path"):
        _parse_status(output)

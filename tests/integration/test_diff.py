import asyncio
import subprocess
from pathlib import Path

import pytest

from eyegitness.application import diff, load_repository_snapshot
from eyegitness.domain import (
    BinaryDiff,
    DiffLine,
    DiffLineKind,
    DiffMode,
    FileSpan,
    RepositoryPath,
    TextDiff,
)


@pytest.mark.parametrize(
    ("mode", "removed", "added"),
    [
        (DiffMode.STAGED, "original", "staged"),
        (DiffMode.UNSTAGED, "staged", "working tree"),
    ],
)
def test_diff_mode(git_repo: Path, mode: DiffMode, removed: str, added: str) -> None:
    repository = RepositoryPath(git_repo)
    path = git_repo / "file.txt"
    path.write_text("original\n")
    subprocess.run(["git", "add", "file.txt"], cwd=git_repo, check=True)
    subprocess.run(["git", "commit", "-qm", "Initial commit"], cwd=git_repo, check=True)
    path.write_text("staged\n")
    subprocess.run(["git", "add", "file.txt"], cwd=git_repo, check=True)
    path.write_text("working tree\n")
    (file,) = asyncio.run(load_repository_snapshot(repository)).files

    result = asyncio.run(diff(repository, file, mode))

    assert isinstance(result, TextDiff)
    (hunk,) = result.hunks
    assert hunk.lines == (
        DiffLine(DiffLineKind.REMOVED, removed),
        DiffLine(DiffLineKind.ADDED, added),
    )


@pytest.mark.parametrize("has_final_newline", [True, False])
def test_untracked_text(git_repo: Path, has_final_newline: bool) -> None:
    repository = RepositoryPath(git_repo)
    (git_repo / "file.txt").write_bytes(b"first\nlast" + (b"\n" if has_final_newline else b""))
    (file,) = asyncio.run(load_repository_snapshot(repository)).files

    result = asyncio.run(diff(repository, file, DiffMode.UNSTAGED))

    assert isinstance(result, TextDiff)
    (hunk,) = result.hunks
    assert hunk.old_span == FileSpan(0, 0)
    assert hunk.new_span == FileSpan(1, 2)
    assert hunk.lines == (
        DiffLine(DiffLineKind.ADDED, "first"),
        DiffLine(DiffLineKind.ADDED, "last", has_newline=has_final_newline),
    )


def test_untracked_empty_file(git_repo: Path) -> None:
    repository = RepositoryPath(git_repo)
    (git_repo / "empty.txt").touch()
    (file,) = asyncio.run(load_repository_snapshot(repository)).files

    assert asyncio.run(diff(repository, file, DiffMode.UNSTAGED)) == TextDiff(
        file=file, hunks=()
    )


def test_untracked_binary_file(git_repo: Path) -> None:
    repository = RepositoryPath(git_repo)
    (git_repo / "binary.dat").write_bytes(b"binary\0content")
    (file,) = asyncio.run(load_repository_snapshot(repository)).files

    assert asyncio.run(diff(repository, file, DiffMode.UNSTAGED)) == BinaryDiff(file=file)


def test_staged_rename_with_edit(git_repo: Path) -> None:
    repository = RepositoryPath(git_repo)
    subprocess.run(["git", "config", "diff.renames", "true"], cwd=git_repo, check=True)
    context = "first line\nsecond line\nthird line\n"
    (git_repo / "old.txt").write_text(context + "before\n")
    subprocess.run(["git", "add", "old.txt"], cwd=git_repo, check=True)
    subprocess.run(["git", "commit", "-qm", "Initial commit"], cwd=git_repo, check=True)
    subprocess.run(["git", "mv", "old.txt", "new.txt"], cwd=git_repo, check=True)
    (git_repo / "new.txt").write_text(context + "after\n")
    subprocess.run(["git", "add", "new.txt"], cwd=git_repo, check=True)
    (file,) = asyncio.run(load_repository_snapshot(repository)).files
    assert file.original_path == Path("old.txt")

    result = asyncio.run(diff(repository, file, DiffMode.STAGED))

    assert isinstance(result, TextDiff)
    (hunk,) = result.hunks
    assert hunk.lines[-2:] == (
        DiffLine(DiffLineKind.REMOVED, "before"),
        DiffLine(DiffLineKind.ADDED, "after"),
    )

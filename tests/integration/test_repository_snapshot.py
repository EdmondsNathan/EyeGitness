import asyncio
from pathlib import Path

import pytest

from eyegitness import git
from eyegitness.application.repository import load_repository_snapshot
from eyegitness.domain import GitFile, UntrackedState


def test_load_snapshot_from_nested_directory(git_repo: Path) -> None:
    nested = git_repo / "src"
    nested.mkdir()
    (nested / "new file.txt").touch()

    snapshot = asyncio.run(load_repository_snapshot(nested))

    assert snapshot.path == git_repo
    assert snapshot.files == (GitFile(path=Path("src/new file.txt"), state=UntrackedState()),)


def test_load_snapshot_with_no_changes(git_repo: Path) -> None:
    snapshot = asyncio.run(load_repository_snapshot(git_repo))

    assert snapshot.files == ()


def test_load_snapshot_outside_repository(tmp_path: Path) -> None:
    with pytest.raises(git.GitCommandError):
        asyncio.run(load_repository_snapshot(tmp_path))

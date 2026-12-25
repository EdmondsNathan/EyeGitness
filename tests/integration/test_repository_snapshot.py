import asyncio
from pathlib import Path

import pytest

from eyegitness.application import discover_repository, git, load_repository_snapshot
from eyegitness.domain import GitFile, UntrackedState


def test_load_snapshot_from_nested_directory(git_repo: Path) -> None:
    nested = git_repo / "src"
    nested.mkdir()
    (nested / "new file.txt").touch()

    repository = asyncio.run(discover_repository(nested))
    snapshot = asyncio.run(load_repository_snapshot(repository))

    assert snapshot.path == git_repo
    assert snapshot.files == (GitFile(path=Path("src/new file.txt"), state=UntrackedState()),)


def test_load_snapshot_with_no_changes(git_repo: Path) -> None:
    repository = asyncio.run(discover_repository(git_repo))
    snapshot = asyncio.run(load_repository_snapshot(repository))

    assert snapshot.files == ()


def test_load_snapshot_outside_repository(tmp_path: Path) -> None:
    with pytest.raises(git.GitCommandError):
        repository = asyncio.run(discover_repository(tmp_path))
        asyncio.run(load_repository_snapshot(repository))

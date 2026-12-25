import asyncio
from pathlib import Path

import pytest

from eyegitness.application import discover_repository, git


def test_discover_repository_root(git_repo: Path) -> None:
    assert asyncio.run(discover_repository(git_repo)) == git_repo


def test_discover_repository_from_nested_directory(git_repo: Path) -> None:
    nested = git_repo / "src" / "eyegitness"
    nested.mkdir(parents=True)

    assert asyncio.run(discover_repository(nested)) == git_repo


def test_discover_repository_outside_repository(tmp_path: Path) -> None:
    with pytest.raises(git.GitCommandError):
        asyncio.run(discover_repository(tmp_path))


def test_discover_repository_missing_directory(tmp_path: Path) -> None:
    missing = tmp_path / "missing"

    with pytest.raises(git.GitIOError):
        asyncio.run(discover_repository(missing))

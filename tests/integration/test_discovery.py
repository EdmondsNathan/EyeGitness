import subprocess
from pathlib import Path

import pytest

import eyegitness.git as git


def test_discover_repository_root(tmp_path: Path) -> None:
    subprocess.run(["git", "init"], cwd=tmp_path, check=True)

    assert git.discover_repository(tmp_path) == tmp_path


def test_discover_repository_from_nested_directory(tmp_path: Path) -> None:
    subprocess.run(["git", "init"], cwd=tmp_path, check=True)
    nested = tmp_path / "src" / "eyegitness"
    nested.mkdir(parents=True)

    assert git.discover_repository(nested) == tmp_path


def test_discover_repository_outside_repository(tmp_path: Path) -> None:
    with pytest.raises(git.GitCommandError):
        git.discover_repository(tmp_path)


def test_discover_repository_missing_directory(tmp_path: Path) -> None:
    missing = tmp_path / "missing"

    with pytest.raises(git.GitIOError):
        git.discover_repository(missing)

import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest

from eyegitness.git import GitCommandError, GitIOError
from eyegitness.git.runner import run_git


def test_run_git_success(tmp_path: Path) -> None:
    with patch("eyegitness.git.runner.subprocess.run") as mock_run:
        mock_run.return_value.stdout = "example output\n"

        result = run_git("status", "--porcelain=v1", "-z", cwd=tmp_path)

        assert result == "example output\n"
        mock_run.assert_called_once_with(
            ["git", "status", "--porcelain=v1", "-z"],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            check=True,
        )


def test_run_git_io_error(tmp_path: Path) -> None:
    error = FileNotFoundError("git executable not found")

    with patch("eyegitness.git.runner.subprocess.run", side_effect=error):
        with pytest.raises(GitIOError) as exc:
            run_git("status", cwd=tmp_path)

    assert str(exc.value) == "Git IO Error: git executable not found"
    assert exc.value.__cause__ is error


def test_run_git_command_error(tmp_path: Path) -> None:
    error = subprocess.CalledProcessError(
        returncode=128,
        cmd=["git", "status"],
        stderr="fatal: not a git repository\n",
    )

    with patch("eyegitness.git.runner.subprocess.run", side_effect=error):
        with pytest.raises(GitCommandError) as exc:
            run_git("status", cwd=tmp_path)

    assert str(exc.value) == "Git Command Error: fatal: not a git repository"
    assert exc.value.__cause__ is error


def test_run_git_empty_stderr(tmp_path: Path) -> None:
    error = subprocess.CalledProcessError(returncode=1, cmd=["git", "status"], stderr="")

    with patch("eyegitness.git.runner.subprocess.run", side_effect=error):
        with pytest.raises(GitCommandError) as exc:
            run_git("status", cwd=tmp_path)

    assert str(exc.value) == f"Git Command Error: {error}"
    assert exc.value.__cause__ is error

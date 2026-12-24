import asyncio
import subprocess
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

import pytest

from eyegitness.git import GitCommandError, GitIOError
from eyegitness.git.runner import run_git


def test_run_git_success(tmp_path: Path) -> None:
    with patch("eyegitness.git.runner.asyncio.create_subprocess_exec") as mock_spawn:
        process = mock_spawn.return_value
        process.communicate = AsyncMock(return_value=(b"example output\n", b""))
        process.returncode = 0

        result = asyncio.run(run_git("status", "--porcelain=v1", "-z", cwd=tmp_path))

        assert result == "example output\n"
        mock_spawn.assert_awaited_once_with(
            "git",
            "status",
            "--porcelain=v1",
            "-z",
            cwd=tmp_path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        process.communicate.assert_awaited_once_with()


def test_run_git_io_error(tmp_path: Path) -> None:
    error = FileNotFoundError("git executable not found")

    with patch("eyegitness.git.runner.asyncio.create_subprocess_exec", side_effect=error):
        with pytest.raises(GitIOError) as exc:
            asyncio.run(run_git("status", cwd=tmp_path))

    assert str(exc.value) == "Git IO Error: git executable not found"
    assert exc.value.__cause__ is error


@pytest.mark.parametrize(
    ("returncode", "stderr"),
    [(128, b"fatal: not a git repository\n"), (1, b"")],
)
def test_run_git_command_error(tmp_path: Path, returncode: int, stderr: bytes) -> None:
    with patch("eyegitness.git.runner.asyncio.create_subprocess_exec") as mock_spawn:
        process = mock_spawn.return_value
        process.communicate = AsyncMock(return_value=(b"", stderr))
        process.returncode = returncode

        with pytest.raises(GitCommandError) as exc:
            asyncio.run(run_git("status", cwd=tmp_path))

    error = exc.value.__cause__
    assert isinstance(error, subprocess.CalledProcessError)
    assert error.returncode == returncode
    assert error.cmd == ["git", "status"]
    assert error.stderr == stderr
    message = "fatal: not a git repository" if stderr else str(error)
    assert str(exc.value) == f"Git Command Error: {message}"


def test_run_git_cancellation(tmp_path: Path) -> None:
    with patch("eyegitness.git.runner.asyncio.create_subprocess_exec") as mock_spawn:
        process = mock_spawn.return_value = Mock(spec=asyncio.subprocess.Process)
        process.returncode = None
        process.communicate = AsyncMock(side_effect=[asyncio.CancelledError(), (b"", b"")])

        with pytest.raises(asyncio.CancelledError):
            asyncio.run(run_git("status", cwd=tmp_path))

        process.kill.assert_called_once_with()
        assert process.communicate.await_count == 2

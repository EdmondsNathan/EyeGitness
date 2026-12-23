import os
import subprocess
from pathlib import Path

from eyegitness.git.exceptions import GitCommandError, GitIOError


def run_git(*args: str, cwd: Path) -> str:
    """Run a Git command in the specified directory and return its stdout."""
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=cwd,
            capture_output=True,
            check=True,
        )
    except OSError as error:
        raise GitIOError(f"Git IO Error: {error}") from error
    except subprocess.CalledProcessError as error:
        message = os.fsdecode(error.stderr.strip())
        raise GitCommandError(f"Git Command Error: {message or error}") from error

    return os.fsdecode(result.stdout)

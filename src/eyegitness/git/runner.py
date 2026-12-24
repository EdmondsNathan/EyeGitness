import asyncio
import os
import subprocess
from pathlib import Path

from eyegitness.git.exceptions import GitCommandError, GitIOError


async def run_git(*args: str, cwd: Path) -> str:
    """Run a Git command in the specified directory and return its stdout."""
    # Start Git Process
    command = ["git", *args]
    try:
        process = await asyncio.create_subprocess_exec(
            *command,
            cwd=cwd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

        # Collect Git Output
        try:
            stdout, stderr = await process.communicate()
        except asyncio.CancelledError:
            # Stop and Reap Git Process
            if process.returncode is None:
                try:
                    process.kill()
                except ProcessLookupError:
                    pass  # Git already exited.
            await process.communicate()
            raise
    except OSError as io_error:
        raise GitIOError(f"Git IO Error: {io_error}") from io_error

    # Check Git Exit Status
    returncode = process.returncode
    assert returncode is not None

    if returncode != 0:
        error = subprocess.CalledProcessError(returncode, command, output=stdout, stderr=stderr)
        message = os.fsdecode(stderr.strip())
        raise GitCommandError(f"Git Command Error: {message or error}") from error

    # Decode Git Output
    return os.fsdecode(stdout)

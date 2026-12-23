from pathlib import Path

from eyegitness.git.runner import run_git


def discover_repository(path: Path) -> Path:
    """Return the Git repository root from the specified path."""
    output = run_git("rev-parse", "--show-toplevel", cwd=path)
    return Path(output.removesuffix("\n"))

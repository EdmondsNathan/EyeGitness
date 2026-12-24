from pathlib import Path

from eyegitness.domain.repository import RepositoryPath
from eyegitness.git.runner import run_git


async def discover_repository(path: Path) -> RepositoryPath:
    """Return the Git repository root from the specified path."""
    output = await run_git("rev-parse", "--show-toplevel", cwd=path)
    return RepositoryPath(Path(output.removesuffix("\n")))

from pathlib import Path

from eyegitness.domain.repository import RepositorySnapshot
from eyegitness.git.commands.discovery import discover_repository
from eyegitness.git.commands.status import status


async def load_repository_snapshot(path: Path) -> RepositorySnapshot:
    root = await discover_repository(path)
    files = tuple(await status(root))
    return RepositorySnapshot(path=root, files=files)

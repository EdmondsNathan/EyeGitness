from eyegitness.domain import RepositoryPath, RepositorySnapshot

from .git import status


async def load_repository_snapshot(path: RepositoryPath) -> RepositorySnapshot:
    return RepositorySnapshot(path=path, files=await status(path))

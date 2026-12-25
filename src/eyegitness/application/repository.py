from eyegitness.domain import RepositoryPath, RepositorySnapshot

from .git import status


async def load_repository_snapshot(repository: RepositoryPath) -> RepositorySnapshot:
    return RepositorySnapshot(path=repository, files=await status(repository))

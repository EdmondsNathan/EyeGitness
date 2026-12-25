from pathlib import Path

from eyegitness.domain import Diff, GitFile, RepositoryPath, RepositorySnapshot
from eyegitness.git import DiffMode, diff, discover_repository, status


async def discover_repository_path(path: Path) -> RepositoryPath:
    return await discover_repository(path)


async def load_repository_snapshot(path: RepositoryPath) -> RepositorySnapshot:
    return RepositorySnapshot(path=path, files=await status(path))


async def load_diff(path: RepositoryPath, file: GitFile, mode: DiffMode) -> Diff:
    return await diff(path, file, mode)

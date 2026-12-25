from pathlib import Path

from eyegitness.domain.diff import Diff
from eyegitness.domain.git_file import GitFile
from eyegitness.domain.repository import RepositoryPath, RepositorySnapshot
from eyegitness.git.commands.diff import DiffMode, diff
from eyegitness.git.commands.discovery import discover_repository
from eyegitness.git.commands.status import status


async def discover_repository_path(path: Path) -> RepositoryPath:
    return await discover_repository(path)


async def load_repository_snapshot(path: RepositoryPath) -> RepositorySnapshot:
    return RepositorySnapshot(path=path, files=await status(path))


async def load_diff(path: RepositoryPath, file: GitFile, mode: DiffMode) -> Diff:
    return await diff(path, file, mode)

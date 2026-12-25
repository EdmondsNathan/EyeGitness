from dataclasses import dataclass
from pathlib import Path
from typing import NewType

from eyegitness.domain.git_file import GitFile

RepositoryPath = NewType("RepositoryPath", Path)


@dataclass(frozen=True)
class RepositorySnapshot:
    path: RepositoryPath
    files: tuple[GitFile, ...]

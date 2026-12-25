import asyncio
import subprocess
from pathlib import Path

from eyegitness.application import git
from eyegitness.domain import FileStatus, GitFile, NormalState, RepositoryPath, UntrackedState


def test_status_empty_repository(git_repo: Path) -> None:
    assert asyncio.run(git.status(RepositoryPath(git_repo))) == ()


def test_status_changed_and_untracked_files(git_repo: Path) -> None:
    subprocess.run(["git", "config", "status.renames", "true"], cwd=git_repo, check=True)

    (git_repo / "modified.py").write_text("original\n")
    (git_repo / "old.py").write_text("rename me\n")
    subprocess.run(["git", "add", "modified.py", "old.py"], cwd=git_repo, check=True)
    subprocess.run(
        [
            "git",
            "commit",
            "--quiet",
            "-m",
            "Initial commit",
        ],
        cwd=git_repo,
        check=True,
    )

    (git_repo / "modified.py").write_text("modified\n")
    (git_repo / "added.py").write_text("added\n")
    subprocess.run(["git", "add", "added.py"], cwd=git_repo, check=True)
    subprocess.run(["git", "mv", "old.py", "new.py"], cwd=git_repo, check=True)
    (git_repo / "untracked").mkdir()
    (git_repo / "untracked" / "new file.txt").touch()

    assert set(asyncio.run(git.status(RepositoryPath(git_repo)))) == {
        GitFile(path=Path("modified.py"), state=NormalState(None, FileStatus.MODIFIED)),
        GitFile(path=Path("added.py"), state=NormalState(FileStatus.ADDED, None)),
        GitFile(
            path=Path("new.py"),
            state=NormalState(FileStatus.RENAMED, None),
            original_path=Path("old.py"),
        ),
        GitFile(path=Path("untracked/new file.txt"), state=UntrackedState()),
    }

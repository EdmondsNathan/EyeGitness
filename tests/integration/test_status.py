import subprocess
from pathlib import Path

import eyegitness.git as git
from eyegitness.domain import FileStatus, GitFile, NormalState, RepositoryPath, UntrackedState


def test_status_empty_repository(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "--quiet"], cwd=tmp_path, check=True)

    assert git.status(RepositoryPath(tmp_path)) == []


def test_status_changed_and_untracked_files(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "--quiet"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "status.renames", "true"], cwd=tmp_path, check=True)

    (tmp_path / "modified.py").write_text("original\n")
    (tmp_path / "old.py").write_text("rename me\n")
    subprocess.run(["git", "add", "modified.py", "old.py"], cwd=tmp_path, check=True)
    subprocess.run(
        [
            "git",
            "commit",
            "--quiet",
            "-m",
            "Initial commit",
        ],
        cwd=tmp_path,
        check=True,
    )

    (tmp_path / "modified.py").write_text("modified\n")
    (tmp_path / "added.py").write_text("added\n")
    subprocess.run(["git", "add", "added.py"], cwd=tmp_path, check=True)
    subprocess.run(["git", "mv", "old.py", "new.py"], cwd=tmp_path, check=True)
    (tmp_path / "untracked").mkdir()
    (tmp_path / "untracked" / "new file.txt").touch()

    assert set(git.status(RepositoryPath(tmp_path))) == {
        GitFile(path=Path("modified.py"), state=NormalState(None, FileStatus.MODIFIED)),
        GitFile(path=Path("added.py"), state=NormalState(FileStatus.ADDED, None)),
        GitFile(
            path=Path("new.py"),
            state=NormalState(FileStatus.RENAMED, None),
            original_path=Path("old.py"),
        ),
        GitFile(path=Path("untracked/new file.txt"), state=UntrackedState()),
    }

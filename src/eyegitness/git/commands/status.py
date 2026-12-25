from pathlib import Path

from eyegitness.domain.git_file import (
    ConflictedState,
    ConflictKind,
    FileState,
    FileStatus,
    GitFile,
    NormalState,
    UntrackedState,
)
from eyegitness.domain.repository import RepositoryPath
from eyegitness.git.exceptions import GitParseError
from eyegitness.git.runner import run_git


async def status(repository: RepositoryPath) -> tuple[GitFile, ...]:
    """Return the status of changed and untracked repository files."""
    output = await run_git(
        "status", "--porcelain=v1", "-z", "--untracked-files=all", cwd=repository
    )
    return _parse_status(output)


def _parse_status(output: str) -> tuple[GitFile, ...]:
    # Validate Status Output
    if not output:
        return tuple()

    if not output.endswith("\0"):
        raise GitParseError("Missing NUL terminator in status output.")

    # Iterate Over NUL-Separated Fields
    files: list[GitFile] = []
    fields = iter(output[:-1].split("\0"))

    for record in fields:
        # Parse Status Record
        if len(record) < 4 or record[2] != " ":
            raise GitParseError(f"Malformed status record: {record!r}")

        state = _parse_xy(record[:2])
        path = Path(record[3:])
        original_path = None

        # Consume Original Path for Renames and Copies
        # Git emits the original path as a separate NUL-delimited field.
        if _has_original_path(state):
            original = next(fields, None)

            if not original:
                raise GitParseError(f"Missing original path for {path!s}")

            original_path = Path(original)

        # Collect File Status
        files.append(
            GitFile(
                path=path,
                state=state,
                original_path=original_path,
            )
        )

    return tuple(files)


def _parse_xy(xy: str) -> FileState:
    # Identify Untracked and Conflicted Files
    if xy == "??":
        return UntrackedState()

    if xy in ConflictKind:
        return ConflictedState(kind=ConflictKind(xy))

    # Decode Index and Working Tree Status
    return NormalState(
        index=_parse_file_status(xy[0]),
        working_tree=_parse_file_status(xy[1]),
    )


def _parse_file_status(char: str) -> FileStatus | None:
    if char == " ":
        return None

    try:
        return FileStatus(char)
    except ValueError as error:
        raise GitParseError(f"Invalid status character: {char!r}") from error


def _has_original_path(state: FileState) -> bool:
    if isinstance(state, NormalState):
        statuses = (FileStatus.RENAMED, FileStatus.COPIED)

        return state.index in statuses or state.working_tree in statuses

    return False

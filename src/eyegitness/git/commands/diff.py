import asyncio
import os
import re
from dataclasses import replace
from enum import Enum, auto

from eyegitness.domain.diff import (
    BinaryDiff,
    Diff,
    DiffHunk,
    DiffLine,
    DiffLineKind,
    FileSpan,
    TextDiff,
)
from eyegitness.domain.git_file import GitFile, UntrackedState
from eyegitness.domain.repository import RepositoryPath
from eyegitness.git.exceptions import GitIOError, GitParseError
from eyegitness.git.runner import run_git

_HUNK_HEADER = re.compile(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(?: (.*))?")


class DiffMode(Enum):
    STAGED = auto()
    UNSTAGED = auto()


# TODO: Add a max bytes parameter
async def diff(repository: RepositoryPath, file: GitFile, mode: DiffMode) -> Diff:
    """Return the diff of a Git file."""
    # Handle Untracked Files
    if isinstance(file.state, UntrackedState):
        return await asyncio.to_thread(_diff_untracked, repository, file)

    # Build Git Diff Arguments
    args = ["diff", "--no-color"]
    if mode == DiffMode.STAGED:
        args.append("--cached")
    args.extend(["--", str(file.path)])
    if file.original_path is not None:
        args.append(str(file.original_path))

    # Run and Parse Git Diff
    output = await run_git(*args, cwd=repository)
    return _parse_diff(output, file)


def _parse_diff(output: str, file: GitFile) -> Diff:
    # Collect Hunks and Detect Binary Output
    hunks: list[DiffHunk] = []
    current_hunk: list[str] = []

    for line in output.removesuffix("\n").split("\n"):
        if line.startswith("@@"):
            if current_hunk:
                hunks.append(_parse_hunk(current_hunk))
            current_hunk = [line]
        elif current_hunk:
            current_hunk.append(line)
        elif line.startswith("Binary Files") and line.endswith(" differ"):
            return BinaryDiff(file=file)

    # Parse Final Hunk
    if current_hunk:
        hunks.append(_parse_hunk(current_hunk))

    return TextDiff(file=file, hunks=tuple(hunks))


def _parse_hunk(raw_hunk: list[str]) -> DiffHunk:
    # Parse Hunk Header
    header, *raw_lines = raw_hunk
    match = _HUNK_HEADER.fullmatch(header)
    if match is None:
        raise GitParseError(f"Malformed hunk header: {header!r}")

    old_start, old_count, new_start, new_count, header_text = match.groups()

    # Parse Hunk Lines
    lines: list[DiffLine] = []
    for raw_line in raw_lines:
        if raw_line == "\\ No newline at end of file":
            if not lines:
                raise GitParseError("Unexpected no newline marker.")

            lines[-1] = replace(lines[-1], has_newline=False)
            continue

        if not raw_line or raw_line[0] not in DiffLineKind:
            raise GitParseError(f"Malformed diff line: {raw_line!r}")

        lines.append(
            DiffLine(
                kind=DiffLineKind(raw_line[0]),
                content=raw_line[1:],
            )
        )

    # Build Hunk with Default Span Counts
    # Git omits the count when a span contains one line.
    return DiffHunk(
        old_span=FileSpan(int(old_start), int(old_count or 1)),
        new_span=FileSpan(int(new_start), int(new_count or 1)),
        header_text=header_text,
        lines=tuple(lines),
    )


def _diff_untracked(repository: RepositoryPath, file: GitFile) -> Diff:
    # Read Untracked File
    path = repository / file.path
    try:
        data = path.read_bytes()
    except OSError as error:
        raise GitIOError(f"Failed to read {path}: {error}") from error

    # Detect Binary Content
    # Git scans the first 8000 bytes for a NUL byte.
    if b"\0" in data[:8000]:
        return BinaryDiff(file=file)

    # Handle Empty Files
    if not data:
        return TextDiff(file=file, hunks=())

    # Split Content and Track the Final Newline
    lines = os.fsdecode(data).split("\n")
    has_final_newline = lines[-1] == ""
    if has_final_newline:
        lines.pop()

    # Mark Every Line as Added
    diff_lines = tuple(
        DiffLine(
            kind=DiffLineKind.ADDED,
            content=line,
            has_newline=index < len(lines) - 1 or has_final_newline,
        )
        for index, line in enumerate(lines)
    )

    # Build the File Addition Hunk
    hunk = DiffHunk(
        old_span=FileSpan(start=0, count=0),
        new_span=FileSpan(start=1, count=len(diff_lines)),
        header_text=None,
        lines=diff_lines,
    )

    return TextDiff(file=file, hunks=(hunk,))

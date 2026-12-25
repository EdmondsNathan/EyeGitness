from pathlib import Path

import pytest

from eyegitness.application.git import GitParseError
from eyegitness.application.git.commands.diff import _parse_diff
from eyegitness.domain import (
    BinaryDiff,
    DiffLine,
    DiffLineKind,
    FileSpan,
    GitFile,
    NormalState,
    TextDiff,
)

FILE = GitFile(Path("file.txt"), NormalState(None, None))


def test_empty_output() -> None:
    assert _parse_diff("", FILE) == TextDiff(file=FILE, hunks=())


def test_binary_output() -> None:
    output = "Binary Files a/file.txt and b/file.txt differ\n"
    assert _parse_diff(output, FILE) == BinaryDiff(file=FILE)


@pytest.mark.parametrize(
    ("header", "body", "old_span", "new_span"),
    [
        ("@@ -2 +3 @@", "-old\n+new\n", FileSpan(2, 1), FileSpan(3, 1)),
        ("@@ -0,0 +1,2 @@", "+one\n+two\n", FileSpan(0, 0), FileSpan(1, 2)),
        ("@@ -1,2 +0,0 @@", "-one\n-two\n", FileSpan(1, 2), FileSpan(0, 0)),
    ],
)
def test_hunk_spans(header: str, body: str, old_span: FileSpan, new_span: FileSpan) -> None:
    result = _parse_diff(f"{header}\n{body}", FILE)

    assert isinstance(result, TextDiff)
    (hunk,) = result.hunks
    assert hunk.old_span == old_span
    assert hunk.new_span == new_span


def test_hunk_header_text_is_optional() -> None:
    output = "@@ -1 +1 @@ section\n-old\n+new\n@@ -10 +10 @@\n-before\n+after\n"

    result = _parse_diff(output, FILE)

    assert isinstance(result, TextDiff)
    assert [hunk.header_text for hunk in result.hunks] == ["section", None]


def test_multiple_hunks_keep_their_own_lines() -> None:
    output = "@@ -1,2 +1,2 @@\n context\n-old\n+new\n@@ -10 +10 @@\n-before\n+after\n"

    result = _parse_diff(output, FILE)

    assert isinstance(result, TextDiff)
    assert [hunk.lines for hunk in result.hunks] == [
        (
            DiffLine(DiffLineKind.CONTEXT, "context"),
            DiffLine(DiffLineKind.REMOVED, "old"),
            DiffLine(DiffLineKind.ADDED, "new"),
        ),
        (
            DiffLine(DiffLineKind.REMOVED, "before"),
            DiffLine(DiffLineKind.ADDED, "after"),
        ),
    ]


@pytest.mark.parametrize("marked_line", ["-old", "+new"])
def test_no_newline_marker_applies_to_preceding_line(marked_line: str) -> None:
    marker = "\\ No newline at end of file\n"
    old_line = "-old\n" + (marker if marked_line == "-old" else "")
    new_line = "+new\n" + (marker if marked_line == "+new" else "")

    result = _parse_diff(f"@@ -1 +1 @@\n{old_line}{new_line}", FILE)

    assert isinstance(result, TextDiff)
    (hunk,) = result.hunks
    assert hunk.lines == (
        DiffLine(DiffLineKind.REMOVED, "old", has_newline=marked_line != "-old"),
        DiffLine(DiffLineKind.ADDED, "new", has_newline=marked_line != "+new"),
    )


@pytest.mark.parametrize(
    ("output", "message"),
    [
        ("@@ invalid @@\n", "Malformed hunk header"),
        ("@@ -1 +1 @@\n?invalid\n", "Malformed diff line"),
        ("@@ -1 +1 @@\n\\ No newline at end of file\n", "Unexpected no newline marker"),
    ],
)
def test_malformed_patch(output: str, message: str) -> None:
    with pytest.raises(GitParseError, match=message):
        _parse_diff(output, FILE)

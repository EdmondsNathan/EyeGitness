class GitError(Exception):
    """Base exception for Git operations."""


class GitIOError(GitError):
    """Failed to execute Git."""


class GitCommandError(GitError):
    """Git returned an unsuccessful exit code."""


class GitParseError(GitError):
    """Failed to parse Git output."""

from app.enum.file_change_type import FileChangeType
from app.responses.merge_request_models import (
    CommitDiff,
    CommitDiffResponse,
    FileChange,
    LineChanges,
    MergeRequestDiffResponse,
    MergeRequestMetadata,
)


def format_merge_request_diff(mr_diff: dict) -> MergeRequestDiffResponse:
    return MergeRequestDiffResponse(
        metadata=format_mr_metadata(mr_diff), files=[format_file_diff(f) for f in mr_diff.get("changes", [])]
    )


def format_commit_wise_diffs(commit_diffs: list[dict]) -> CommitDiffResponse:
    formatted_commits = []

    for commit in commit_diffs:
        formatted_commit = CommitDiff(
            sha=commit["sha"],
            author=commit["author"],
            message=commit["message"],
            files=[format_file_diff(f) for f in commit["diffs"]],
        )
        formatted_commits.append(formatted_commit)

    return CommitDiffResponse(commits=formatted_commits)


def format_mr_metadata(mr_diff: dict) -> MergeRequestMetadata:
    return MergeRequestMetadata(
        title=mr_diff.get("title"),
        author=mr_diff.get("author"),
        description=mr_diff.get("description"),
        state=mr_diff.get("state"),
    )


def format_file_diff(file_diff: dict) -> FileChange:
    return FileChange(
        file=file_diff["new_path"], change_type=detect_change_type(file_diff), changes=extract_diff_lines(file_diff)
    )


def detect_change_type(file_diff: dict) -> FileChangeType:
    if file_diff["new_file"]:
        return FileChangeType.NEW
    if file_diff["deleted_file"]:
        return FileChangeType.DELETED
    if file_diff["renamed_file"]:
        return FileChangeType.RENAMED
    return FileChangeType.MODIFIED


def extract_diff_lines(file_diff: dict) -> LineChanges:
    added, removed = [], []
    for line in file_diff["diff"].splitlines():
        if line.startswith("+") and not line.startswith("++"):
            added.append(line)
        elif line.startswith("-") and not line.startswith("--"):
            removed.append(line)
    return LineChanges(added=added, removed=removed)

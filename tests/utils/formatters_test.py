import pytest

from app.responses.merge_request_models import FileChangeType
from app.utils.formatters import (
    detect_change_type,
    extract_diff_lines,
    format_commit_wise_diffs,
    format_file_diff,
    format_merge_request_diff,
    format_mr_metadata,
)


@pytest.mark.parametrize(
    "file_diff,expected_added,expected_removed",
    [
        ({"diff": "+added line\n-removed line\n context"}, ["+added line"], ["-removed line"]),
        ({"diff": "+line1\n+line2\n-line3"}, ["+line1", "+line2"], ["-line3"]),
        ({"diff": " context line"}, [], []),
    ],
)
def test_extract_diff_lines(file_diff, expected_added, expected_removed):
    result = extract_diff_lines(file_diff)
    assert result.added == expected_added
    assert result.removed == expected_removed


@pytest.mark.parametrize(
    "file_diff,expected_type",
    [
        ({"new_file": True, "deleted_file": False, "renamed_file": False}, FileChangeType.NEW),
        ({"new_file": False, "deleted_file": True, "renamed_file": False}, FileChangeType.DELETED),
        ({"new_file": False, "deleted_file": False, "renamed_file": True}, FileChangeType.RENAMED),
        ({"new_file": False, "deleted_file": False, "renamed_file": False}, FileChangeType.MODIFIED),
    ],
)
def test_detect_change_type(file_diff, expected_type):
    assert detect_change_type(file_diff) == expected_type


def test_format_file_diff():
    file_diff = {
        "new_path": "app/test.py",
        "new_file": True,
        "deleted_file": False,
        "renamed_file": False,
        "diff": "+line1\n-line2",
    }
    result = format_file_diff(file_diff)
    assert result.file == "app/test.py"
    assert result.change_type == FileChangeType.NEW
    assert result.changes.added == ["+line1"]
    assert result.changes.removed == ["-line2"]


def test_format_mr_metadata():
    mr = {"title": "Test MR", "author": "Alice", "description": "Desc", "state": "opened"}
    result = format_mr_metadata(mr)
    assert result.title == "Test MR"
    assert result.author == "Alice"
    assert result.description == "Desc"
    assert result.state == "opened"


def test_format_merge_request_diff():
    mr = {
        "title": "MR1",
        "author": "Bob",
        "description": "Some desc",
        "state": "opened",
        "changes": [
            {"new_path": "file1.py", "new_file": True, "deleted_file": False, "renamed_file": False, "diff": "+a\n-b"}
        ],
    }
    result = format_merge_request_diff(mr)
    assert result.metadata.title == "MR1"
    assert len(result.files) == 1
    file_change = result.files[0]
    assert file_change.file == "file1.py"
    assert file_change.change_type == FileChangeType.NEW
    assert file_change.changes.added == ["+a"]
    assert file_change.changes.removed == ["-b"]


def test_format_commit_wise_diffs():
    commits = [
        {
            "sha": "abc123",
            "author": "Carol",
            "message": "Initial commit",
            "diffs": [
                {
                    "new_path": "file2.py",
                    "new_file": False,
                    "deleted_file": False,
                    "renamed_file": False,
                    "diff": "+x\n-y",
                }
            ],
        }
    ]
    result = format_commit_wise_diffs(commits)
    assert len(result.commits) == 1
    commit = result.commits[0]
    assert commit.sha == "abc123"
    assert commit.author == "Carol"
    assert commit.message == "Initial commit"
    assert len(commit.files) == 1
    file_change = commit.files[0]
    assert file_change.file == "file2.py"
    assert file_change.changes.added == ["+x"]
    assert file_change.changes.removed == ["-y"]

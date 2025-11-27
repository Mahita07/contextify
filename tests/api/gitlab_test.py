from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

GITLAB_REQUEST_TARGET = "app.api.gitlab.make_gitlab_request"
FORMAT_MR_DIFF_TARGET = "app.api.gitlab.format_merge_request_diff"
FORMAT_COMMIT_DIFFS_TARGET = "app.api.gitlab.format_commit_wise_diffs"

ENCODED_PATH = "namespace%2Fproject"
MR_IID = "1"
COMMIT_SHA = "abc12345"


def test_get_gitlab_user():
    with patch(GITLAB_REQUEST_TARGET, return_value={"id": 1, "username": "test-user"}) as mock_req:
        response = client.get("/api/gitlab/user")
        assert response.status_code == 200
        assert response.json() == {"id": 1, "username": "test-user"}
        mock_req.assert_called_once_with("user")


def test_get_gitlab_project():
    with patch(GITLAB_REQUEST_TARGET, return_value={"id": 123, "name": "demo"}) as mock_req:
        response = client.get("/api/gitlab/project", params={"encoded_path": ENCODED_PATH})
        assert response.status_code == 200
        assert response.json() == {"id": 123, "name": "demo"}
        mock_req.assert_called_once_with(f"projects/{ENCODED_PATH}")


def test_get_merge_request():
    mock_mr = {"id": 1, "title": "Sample MR"}
    with patch(GITLAB_REQUEST_TARGET, return_value=mock_mr) as mock_req:
        response = client.get(
            "/api/gitlab/merge_request",
            params={"encoded_path": ENCODED_PATH, "mr_iid": MR_IID},
        )
        assert response.status_code == 200
        assert response.json() == mock_mr
        mock_req.assert_called_once_with(f"projects/{ENCODED_PATH}/merge_requests/{MR_IID}")


def test_get_whole_mr_diff():
    mock_mr_data = {
        "title": "Fix bug",
        "author": {"name": "Alice"},
        "description": "This fixes a bug",
        "state": "opened",
        "changes": [
            {
                "new_path": "file.py",
                "diff": "+print('x')",
                "new_file": False,
                "deleted_file": False,
                "renamed_file": False,
            }
        ],
    }

    formatted = {
        "metadata": {
            "title": "Fix bug",
            "author": "Alice",
            "description": "This fixes a bug",
            "state": "opened",
        },
        "files": [],
    }

    with patch(GITLAB_REQUEST_TARGET, return_value=mock_mr_data), patch(FORMAT_MR_DIFF_TARGET, return_value=formatted):
        response = client.get(
            "/api/gitlab/merge_request/changes",
            params={"encoded_path": ENCODED_PATH, "mr_iid": MR_IID},
        )
        assert response.status_code == 200
        assert response.json() == formatted


def test_get_per_commit_diffs():
    commits = [
        {"id": "abc123", "author_name": "Bob", "message": "Initial commit"},
        {"id": "def456", "author_name": "Alice", "message": "Add feature"},
    ]

    diffs_commit1 = [
        {"new_path": "main.py", "diff": "+print('hi')", "new_file": True, "deleted_file": False, "renamed_file": False}
    ]

    diffs_commit2 = [
        {
            "new_path": "feature.py",
            "diff": "+def feature()",
            "new_file": True,
            "deleted_file": False,
            "renamed_file": False,
        }
    ]

    expected_formatted = {
        "commits": [
            {"sha": "abc123", "author": "Bob", "message": "Initial commit", "files": []},
            {"sha": "def456", "author": "Alice", "message": "Add feature", "files": []},
        ]
    }

    with (
        patch(GITLAB_REQUEST_TARGET, side_effect=[commits, diffs_commit1, diffs_commit2]) as mock_req,
        patch(FORMAT_COMMIT_DIFFS_TARGET, return_value=expected_formatted) as mock_fmt,
    ):
        response = client.get(
            "/api/gitlab/merge_request/commits",
            params={"encoded_path": ENCODED_PATH, "mr_iid": MR_IID},
        )

        assert response.status_code == 200
        assert response.json() == expected_formatted

        assert mock_req.call_args_list[0][0][0] == f"projects/{ENCODED_PATH}/merge_requests/{MR_IID}/commits"
        assert "repository/commits/abc123/diff" in mock_req.call_args_list[1][0][0]
        assert "repository/commits/def456/diff" in mock_req.call_args_list[2][0][0]

        mock_fmt.assert_called_once()


def test_get_merge_request_discussions():
    mock_discussions = [
        {
            "id": "1",
            "notes": [{"id": 10, "body": "Looks good"}],
        }
    ]

    with patch(GITLAB_REQUEST_TARGET, return_value=mock_discussions) as mock_req:
        response = client.get(
            "/api/gitlab/merge_request/discussions",
            params={"encoded_path": ENCODED_PATH, "mr_iid": MR_IID},
        )

        assert response.status_code == 200
        assert response.json() == mock_discussions

        mock_req.assert_called_once_with(f"projects/{ENCODED_PATH}/merge_requests/{MR_IID}/discussions")


def test_get_commit_diff():
    commit_sha = "abc12345"

    commit_data = {"id": commit_sha, "author_name": "Bob", "message": "Fix bug"}
    diffs = [{"new_path": "fix.py", "diff": "+fixed", "new_file": False, "deleted_file": False, "renamed_file": False}]

    expected_formatted = {"commits": [{"sha": commit_sha, "author": "Bob", "message": "Fix bug", "files": []}]}

    with (
        patch(GITLAB_REQUEST_TARGET, side_effect=[commit_data, diffs]) as mock_req,
        patch(FORMAT_COMMIT_DIFFS_TARGET, return_value=expected_formatted) as mock_fmt,
    ):
        response = client.get(
            "/api/gitlab/commit",
            params={"encoded_path": ENCODED_PATH, "sha": commit_sha},
        )

        assert response.status_code == 200
        assert response.json() == expected_formatted

        assert mock_req.call_args_list[0][0][0] == f"projects/{ENCODED_PATH}/repository/commits/{commit_sha}"
        assert mock_req.call_args_list[1][0][0] == f"projects/{ENCODED_PATH}/repository/commits/{commit_sha}/diff"

        mock_fmt.assert_called_once()

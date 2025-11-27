from fastapi import APIRouter, Query

from app.client.gitlab_client import make_gitlab_request
from app.utils.formatters import format_commit_wise_diffs, format_merge_request_diff

router = APIRouter()


@router.get("/user")
def get_gitlab_user():
    """Fetch authenticated user"""
    endpoint = "user"
    response = make_gitlab_request(endpoint)
    return response


@router.get("/project")
def get_gitlab_project(
    encoded_path: str = Query(..., description="URL-encoded GitLab project path (e.g. group%2Frepo)"),
):
    """Fetch project info using encoded project path."""

    endpoint = f"projects/{encoded_path}"
    response = make_gitlab_request(endpoint)
    return response


@router.get("/merge_request")
def get_merge_request(
    encoded_path: str = Query(..., description="URL-encoded project path (e.g. group%2Frepo)"),
    mr_iid: str = Query(..., description="Merge Request IID"),
):
    """Fetch MR details using encoded project path and MR IID."""

    endpoint = f"projects/{encoded_path}/merge_requests/{mr_iid}"
    response = make_gitlab_request(endpoint)
    return response


@router.get("/merge_request/changes")
def get_whole_mr_diff(
    encoded_path: str = Query(..., description="URL-encoded project path (e.g. group%2Frepo)"),
    mr_iid: str = Query(..., description="Merge Request IID"),
):
    """Fetch MR changes using encoded project path and MR IID."""

    endpoint = f"projects/{encoded_path}/merge_requests/{mr_iid}/changes"
    mr_data = make_gitlab_request(endpoint)

    result = {
        "title": mr_data.get("title"),
        "author": mr_data.get("author", {}).get("name"),
        "description": mr_data.get("description"),
        "state": mr_data.get("state"),
        "changes": mr_data.get("changes"),
    }

    return format_merge_request_diff(result)


@router.get("/merge_request/commits")
def get_per_commit_diffs(
    encoded_path: str = Query(..., description="URL-encoded project path (e.g. group%2Frepo)"),
    mr_iid: str = Query(..., description="Merge Request IID"),
):
    """Fetch per-commit diffs using encoded project path and MR IID."""

    commits_endpoint = f"projects/{encoded_path}/merge_requests/{mr_iid}/commits"
    commits = make_gitlab_request(commits_endpoint)

    commit_diffs = []

    for commit in commits:
        sha = commit.get("id")

        commit_endpoint = f"projects/{encoded_path}/repository/commits/{sha}/diff"
        diffs = make_gitlab_request(commit_endpoint)

        commit_diffs.append(
            {
                "sha": sha,
                "author": commit.get("author_name"),
                "message": commit.get("message"),
                "diffs": diffs,
            }
        )

    return format_commit_wise_diffs(commit_diffs)


@router.get("/merge_request/discussions")
def get_merge_request_discussions(
    mr_iid: str = Query(..., description="Merge Request IID"),
    encoded_path: str = Query(..., description="URL-encoded GitLab project path (e.g. group%2Frepo)"),
):
    """
    Fetch all discussions (threaded comments) for a Merge Request
    using MR IID and encoded project path.

    Args:
        mr_iid (str): Merge Request IID.
        encoded_path (str): URL-encoded GitLab project path.

    Returns:
        list: List of discussion threads for the Merge Request.
    """

    discussions_endpoint = f"projects/{encoded_path}/merge_requests/{mr_iid}/discussions"

    discussions = make_gitlab_request(discussions_endpoint)

    return discussions


@router.get("/commit")
def get_commit_diff(
    encoded_path: str = Query(..., description="URL-encoded GitLab project path (e.g. group%2Frepo)"),
    sha: str = Query(..., description="Commit SHA"),
):
    """Fetch diff for a specific commit using encoded project path and commit SHA."""

    commit_endpoint = f"projects/{encoded_path}/repository/commits/{sha}"
    commit_data = make_gitlab_request(commit_endpoint)

    diff_endpoint = f"projects/{encoded_path}/repository/commits/{sha}/diff"
    diffs = make_gitlab_request(diff_endpoint)

    commit_info = {
        "sha": commit_data.get("id"),
        "author": commit_data.get("author_name"),
        "message": commit_data.get("message"),
        "diffs": diffs,
    }

    return format_commit_wise_diffs([commit_info])

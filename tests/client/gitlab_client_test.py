from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException

from app.client.gitlab_client import make_gitlab_request


class MockSettings:
    GITLAB_PRIVATE_TOKEN = "fake_token"
    CONTENT_TYPE = "application/json"


@pytest.fixture(autouse=True)
def mock_settings(monkeypatch):
    monkeypatch.setattr("app.client.gitlab_client.settings", MockSettings)


def test_for_successful_request():
    endpoint = "projects/123"
    mock_response = {"id": 123, "name": "Test Project"}

    mock_get = MagicMock()
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = mock_response

    with patch("app.client.gitlab_client.requests.get", mock_get):
        result = make_gitlab_request(endpoint)

    mock_get.assert_called_once()
    assert result == mock_response
    called_url = mock_get.call_args[0][0]
    assert endpoint in called_url
    headers = mock_get.call_args[1]["headers"]
    assert headers["Private-Token"] == MockSettings.GITLAB_PRIVATE_TOKEN


def test_for_failed_request():
    endpoint = "projects/123"
    mock_error_response = {"message": "Not Found"}

    mock_get = MagicMock()
    mock_get.return_value.status_code = 404
    mock_get.return_value.json.return_value = mock_error_response

    with patch("app.client.gitlab_client.requests.get", mock_get):
        with pytest.raises(HTTPException) as exc_info:
            make_gitlab_request(endpoint)
        assert exc_info.value.status_code == 404
        assert exc_info.value.detail == mock_error_response

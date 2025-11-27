import requests
from fastapi import HTTPException

from app.core.config import settings


def make_gitlab_request(endpoint: str, params: dict = None):
    url = f"https://gitlab.com/api/v4/{endpoint}"
    headers = {"Private-Token": settings.GITLAB_PRIVATE_TOKEN, "Content-Type": settings.CONTENT_TYPE}
    response = requests.get(url, headers=headers, params=params)

    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail=response.json())
    return response.json()

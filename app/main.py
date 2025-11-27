from fastapi import FastAPI

from app.api import gitlab

app = FastAPI(title="GitLab API Proxy")

app.include_router(gitlab.router, prefix="/api/gitlab", tags=["GitLab"])

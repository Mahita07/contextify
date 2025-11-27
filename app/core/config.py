import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    GITLAB_PRIVATE_TOKEN: str = os.getenv("GITLAB_PRIVATE_TOKEN")
    CONTENT_TYPE: str = "application/json"

    def __init__(self):
        if not self.GITLAB_PRIVATE_TOKEN:
            raise RuntimeError("GITLAB_PRIVATE_TOKEN environment variable is not set!")


settings = Settings()

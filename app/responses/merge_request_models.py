from typing import List, Optional

from pydantic import BaseModel

from app.enum.file_change_type import FileChangeType


class MergeRequestMetadata(BaseModel):
    title: str
    author: str
    description: Optional[str]
    state: str


class LineChanges(BaseModel):
    added: List[str]
    removed: List[str]


class FileChange(BaseModel):
    file: str
    change_type: FileChangeType
    changes: LineChanges


class CommitDiff(BaseModel):
    sha: str
    author: str
    message: str
    files: List[FileChange]


class CommitDiffResponse(BaseModel):
    commits: List[CommitDiff]


class MergeRequestDiffResponse(BaseModel):
    metadata: MergeRequestMetadata
    files: List[FileChange]

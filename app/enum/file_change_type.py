from enum import Enum


class FileChangeType(str, Enum):
    NEW = "new file"
    MODIFIED = "modified"
    DELETED = "deleted file"
    RENAMED = "renamed file"

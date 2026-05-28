from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel


class TaskType(str, Enum):
    COMPILE_PYTHON = "compile_python"
    DOWNLOAD_BASE64 = "download_base64"
    GET_S3_URLS = "get_s3_url"


class TaskExecutionRequest(BaseModel):
    task: TaskType
    context: str
    params: Optional[Any] = None

from enum import Enum


class Status(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"

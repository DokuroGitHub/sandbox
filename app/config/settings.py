import os
import uuid
from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()


class Settings(BaseSettings):
    SERVER_ID: str = str(uuid.uuid4())

    # apm
    ELASTIC_APM_SERVICE_NAME: str = Field("sandbox")
    ELASTIC_APM_SERVER_URL: str = Field("http://apm-server.ict.frt.vn")
    ELASTIC_APM_API_KEY: str = Field("")
    ELASTIC_APM_ENVIRONMENT: str = Field("CI")

    # elk
    ELK_LOG_NODE: str = Field("https://log-ingest.ict.frt.vn")
    ELK_LOG_INDEX_PREFIX: str = Field("logs-ci-fai-core-sandbox")
    ELK_LOG_LEVEL: str = Field("INFO")

    # s3
    S3_URL: str = Field("")
    S3_ACCESS_KEY: str = Field("")
    S3_SECRET_KEY: str = Field("")
    S3_BUCKET_NAME: str = Field("")
    S3_KEY_PREFIX: str = Field("")

    # redis
    REDIS_URL: str = Field("redis://:password@localhost:6379/0")
    TASK_CHANNEL: str = Field("sandbox:task:incoming")

    # sandbox settings
    BASE_WORK_DIR: str = Field("sandbox_temp")
    DISPATCH_TASK_TIMEOUT_SECONDS: int = Field(60)
    CLEANUP_INTERVAL_SECONDS: int = Field(60)
    SESSION_TTL_SECONDS: int = Field(3600)
    S3_PRESIGNED_URL_EXPIRATION_SECONDS: int = Field(3600)

    # Make the instance immutable
    model_config = SettingsConfigDict(extra="ignore", frozen=True)

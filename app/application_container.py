import os
import boto3
import logging
from dotenv import load_dotenv
from dependency_injector import containers, providers
from app.config.settings import Settings
from app.services.s3_service import S3Service
from app.services.sandbox_service import SandboxService
from app.services.worker_service import WorkerService


load_dotenv()


def _export_env(config):
    from contextlib import suppress

    for k, v in config.items():
        if k == k.upper():
            with suppress(Exception):
                os.environ[k] = v
    yield


def _init_log(config):
    if config and "version" in config:
        try:
            logging.config.dictConfig(config)
        except:
            logging.exception("Error when config log", exc_info=True)
        logging.raiseExceptions = True
        yield

        logging.shutdown()
    else:
        yield


class ApplicationContainer(containers.DeclarativeContainer):
    # Configuration
    config = providers.Configuration()
    wiring_config = containers.WiringConfiguration(modules=["app.routes.api"])

    # Settings singleton
    settings = providers.Singleton(Settings)

    # Environment and logging setup
    environ = providers.Resource(_export_env, config=config)
    log = providers.Resource(_init_log, config=config.log)

    # Logger
    logger = providers.Singleton(logging.getLogger, "app")

    # clients
    s3_client = providers.Singleton(
        boto3.client,
        service_name="s3",
        aws_access_key_id=settings().S3_ACCESS_KEY,
        aws_secret_access_key=settings().S3_SECRET_KEY,
        endpoint_url=settings().S3_URL,
        region_name="sgn",
    )

    # services
    s3_service = providers.Singleton(
        S3Service,
        client=s3_client,
        bucket_name=settings().S3_BUCKET_NAME,
        key_prefix=settings().S3_KEY_PREFIX,
    )

    sandbox_service = providers.Singleton(
        SandboxService,
        settings=settings,
        logger=logger,
        s3_service=s3_service,
    )

    worker_service = providers.Singleton(
        WorkerService,
        settings=settings,
        logger=logger,
        sandbox_service=sandbox_service,
    )

import asyncio
from contextlib import asynccontextmanager
import logging
import warnings
from dotenv import load_dotenv
from fastapi import FastAPI, responses
from elasticapm.contrib.starlette import make_apm_client, ElasticAPM
from app.application_container import ApplicationContainer
from app.routes.api import api_router
from app.utils.exceptions import AppException
from app.utils.exception_handlers import app_exception_handler

# Diable log
warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")
warnings.simplefilter(action="ignore", category=FutureWarning)

# Load environment variables
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    container: ApplicationContainer = app.container
    logger: logging.Logger = container.logger()

    # Start background worker
    try:
        worker = container.worker_service()
        app.state.worker_task = asyncio.create_task(worker.start())
        logger.info("Background worker started.")
    except Exception as e:
        logger.exception("Failed to start background worker.")
        raise

    yield  # App is now running

    # Graceful shutdown
    worker_task = getattr(app.state, "worker_task", None)
    if worker_task:
        worker_task.cancel()
        try:
            await worker_task
            logger.info("Worker task completed successfully on shutdown.")
        except asyncio.CancelledError:
            logger.warning("Worker task was cancelled during shutdown.")
        except Exception as e:
            logger.exception(f"Worker task raised exception during shutdown: {e}")

    try:
        container.shutdown_resources()
        logger.info("Container resources shut down cleanly.")
    except Exception as e:
        logger.exception(f"Failed to shut down resources: {e}")


def create_app() -> FastAPI:
    container = ApplicationContainer()
    container.config.from_yaml("app/config/log_config.yml")
    container.init_resources()

    settings = container.settings()

    apm_config = {
        "SERVICE_NAME": settings.ELASTIC_APM_SERVICE_NAME,
        "SERVER_URL": settings.ELASTIC_APM_SERVER_URL,
        "ENVIRONMENT": settings.ELASTIC_APM_ENVIRONMENT,
        "SECRET_TOKEN": settings.ELASTIC_APM_API_KEY,
        "LOGLEVEL": settings.ELK_LOG_LEVEL,
        "CAPTURE_BODY": "all",
    }
    apm_client = make_apm_client(apm_config)

    # Create FastAPI app and add APM middleware
    app = FastAPI(
        docs_url="/docs",
        lifespan=lifespan,
        default_response_class=responses.ORJSONResponse,
        debug=True,
    )
    app.container = container
    app.include_router(api_router)
    app.add_middleware(ElasticAPM, client=apm_client)
    app.add_exception_handler(AppException, app_exception_handler)

    return app


app = create_app()


@app.get(
    "/",
    tags=["healthcheck"],
    summary="Perform a Health Check",
    response_description="Return HTTP Status Code 200 (OK)",
)
def get_health():
    return "ok"


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, port=8000, host="0.0.0.0")

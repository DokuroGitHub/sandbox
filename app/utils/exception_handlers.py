import logging
import traceback
from fastapi import Request
from fastapi.responses import ORJSONResponse
from .exceptions import AppException


async def app_exception_handler(request: Request, exc: AppException):
    logger = logging.getLogger("app")
    status_code = getattr(exc, "status_code", 500)
    logger.exception(
        f"{str(exc)}",
        extra={"statuscode": status_code, "traceback": traceback.format_exc()},
    )

    return ORJSONResponse(
        status_code=status_code,
        content={"status_code": status_code, "message": str(exc)},
    )

import inspect
import json
import os
import re
from typing import Optional
from fastapi import APIRouter, Depends
from fastapi.responses import ORJSONResponse
from dependency_injector.wiring import inject, Provide
from app.application_container import ApplicationContainer
from app.models.task_execution_request import TaskExecutionRequest
from app.services.sandbox_service import SandboxService
from app.utils.exceptions import AppException, NotFoundException
import os
from fastapi import APIRouter
from fastapi.responses import FileResponse

api_router = APIRouter()


@api_router.get("/")
def root():
    return f"Hello from {os.environ.get('ENV','UNSET')}-fai-core-sandbox"


@api_router.post("/api/task-execution")
@inject
async def task_execution(
    request: TaskExecutionRequest,
    sandbox: SandboxService = Depends(Provide[ApplicationContainer.sandbox_service]),
):
    try:
        params = {}

        if request.params:
            if isinstance(request.params, dict):
                params = request.params
            elif isinstance(request.params, str):
                try:
                    params = json.loads(request.params)
                except json.JSONDecodeError:
                    pass

        user_id = params.get("user_id")
        if not user_id:
            match = re.search(r"sandbox_temp/([^/]+)/", request.context)
            user_id = match.group(1) if match else "default_user"

        data = await sandbox.dispatch_task(
            task_type=request.task,
            context=request.context,
            user_id=user_id,
            timeout=params.get("timeout", 10),
        )

        result = ORJSONResponse(status_code=200, content=data)
        return result

    except Exception as e:
        raise AppException(
            f"{__name__}.{inspect.currentframe().f_code.co_name} error: {e}"
        )


@api_router.get("/api/download")
async def download_file(file_path: str):
    if not os.path.isfile(file_path):
        raise NotFoundException(message="File not found")

    return FileResponse(
        path=file_path,
        filename=os.path.basename(file_path),
        media_type="application/octet-stream",
    )


@api_router.get("/api/list_files")
@inject
async def download_file(
    file_path: Optional[str] = "./sandbox_temp",
    sandbox: SandboxService = Depends(Provide[ApplicationContainer.sandbox_service]),
):
    return ORJSONResponse(status_code=200, content=sandbox.list_files(file_path))

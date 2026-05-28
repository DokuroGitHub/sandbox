from app.config.settings import Settings
from app.models.task_execution_request import TaskType
from app.services.sandbox_service import SandboxService
import redis.asyncio as redis
import json
import logging


class WorkerService:
    def __init__(
        self,
        settings: Settings,
        logger: logging.Logger,
        sandbox_service: SandboxService,
    ):
        self.settings = settings
        self.logger = logger
        self.sandbox = sandbox_service
        self.redis = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
        self.pubsub = self.redis.pubsub()

    async def start(self):
        self.logger.info(
            f"Server [{self.settings.SERVER_ID}] WorkerService starting..."
        )
        await self.pubsub.subscribe(self.settings.TASK_CHANNEL)
        self.logger.info(
            f"Server [{self.settings.SERVER_ID}] subscribed to [{self.settings.TASK_CHANNEL}]"
        )

        async for message in self.pubsub.listen():
            if message["type"] != "message":
                continue
            try:
                task = json.loads(message["data"])
                await self._handle_task(task)
            except Exception as e:
                self.logger.error(f"Error processing task: {str(e)}")

    async def _handle_task(self, task: dict):
        task_type = task.get("task_type")
        task_id = task.get("task_id")
        target_server_id = task.get("target_server_id")
        user_id = task.get("user_id")
        context = task.get("context")

        if target_server_id != self.settings.SERVER_ID:
            return

        self.logger.info(
            f"Server [{self.settings.SERVER_ID}] handling task [{task_id}] for user [{user_id}]"
        )

        # Set user-server key with TTL in seconds
        await self.redis.set(
            f"sandbox:user:{user_id}:server",
            self.settings.SERVER_ID,
            ex=self.settings.SESSION_TTL_SECONDS,
        )

        # Run code based on task type
        handler_map = {
            TaskType.COMPILE_PYTHON: self._handle_compile_python,
            TaskType.DOWNLOAD_BASE64: self._handle_download_base64,
            TaskType.GET_S3_URLS: self._handle_get_s3_urls,
        }

        handler = handler_map.get(task_type)

        if handler:
            result = await handler(task_id=task_id, context=context, user_id=user_id)
        else:
            self.logger.warning(f"Unknown task type: {task_type}")
            result = {"error": f"Unknown task type: {task_type}"}

        # Publish result
        await self.redis.publish(
            f"sandbox:task:result:{task_id}",
            json.dumps(
                {
                    "task_id": task_id,
                    "user_id": user_id,
                    "status": result.get("status"),
                    "data": result.get("data"),
                    "error": result.get("error"),
                    "message": result.get("message"),
                }
            ),
        )

    async def _handle_compile_python(
        self,
        task_id: str,
        context: str,
        user_id: str,
    ):
        return await self.sandbox.compile_python(
            task_id=task_id,
            code=context,
            user_id=user_id,
        )

    async def _handle_download_base64(self, task_id: str, context: str, user_id: str):
        return await self.sandbox.download_base64(task_id=task_id, file_path=context)

    async def _handle_get_s3_urls(self, task_id: str, context: str, user_id: str):
        return await self.sandbox.get_s3_urls(task_id=task_id, file_paths=context)

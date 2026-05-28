import asyncio
import base64
import json
import os
import re
import shutil
import textwrap
import ast
import threading
import time
from pathlib import Path
from typing import List
import uuid
import redis
from app.config.constants import Status
from app.config.settings import Settings
from app.models.task_execution_request import TaskType
from app.services.s3_service import S3Service

# lib for files
import pandas as _
from fpdf import FPDF as _
from openpyxl import Workbook as _


class SandboxService:
    def __init__(self, settings: Settings, logger, s3_service: S3Service):
        self.settings = settings
        self.logger = logger
        os.makedirs(self.settings.BASE_WORK_DIR, exist_ok=True)
        self._start_cleanup_thread(interval=self.settings.CLEANUP_INTERVAL_SECONDS)
        self.redis = redis.Redis.from_url(
            self.settings.REDIS_URL, decode_responses=True
        )
        self.pubsub = self.redis.pubsub()
        self.s3_service = s3_service

    def _create_user_dir(self, user_id: str) -> str:
        user_id = re.sub(r'[\/\\\n\r\t:*?"<>|]', "_", user_id)
        dir_path = os.path.join(self.settings.BASE_WORK_DIR, user_id)
        mnt_data_path = os.path.join(dir_path, "mnt/data")
        os.makedirs(mnt_data_path, exist_ok=True)
        os.utime(dir_path, None)
        self.logger.info(
            f"Server [{self.settings.SERVER_ID}] Session [{dir_path}] created"
        )
        return dir_path

    def _start_cleanup_thread(self, interval):
        def cleanup():
            while True:
                try:
                    now = time.time()
                    for user_dir in os.listdir(self.settings.BASE_WORK_DIR):
                        dir_path = os.path.join(self.settings.BASE_WORK_DIR, user_dir)
                        if os.path.isdir(dir_path):
                            last_used = os.path.getmtime(dir_path)
                            if now - last_used > self.settings.SESSION_TTL_SECONDS:
                                shutil.rmtree(dir_path)
                                self.logger.info(
                                    f"Server [{self.settings.SERVER_ID}] Session [{dir_path}] deleted"
                                )
                    time.sleep(interval)
                except Exception as e:
                    self.logger.error(f"Cleanup error: {str(e)}")
                    time.sleep(interval)

        thread = threading.Thread(target=cleanup, daemon=True)
        thread.start()

    async def compile_python(
        self,
        task_id: str,
        code: str = None,
        user_id: str = "default_user",
    ) -> dict:
        try:
            # Create working dir
            working_dir = self._create_user_dir(user_id)

            # Normalize
            if not code or code.strip() == "string":
                code = """
import string
return string.ascii_letters
"""
            code = code.replace('"mnt/data/', '"/mnt/data/').replace(
                '"/mnt/data/', f'"{os.path.join(working_dir, "mnt/data")}/'
            )
            code = textwrap.dedent(code).strip()
            self.logger.info(f"task [{task_id}] code:\n{code}")

            # Prepare execution context
            exec_context = {}

            # Try to detect return statement
            has_top_level_return = self._has_top_level_return(code)

            if has_top_level_return:
                # Wrap in function and call it
                wrapped_code = f"def __user_code__():\n{textwrap.indent(code, '    ')}"
                exec(wrapped_code, exec_context)
                result = exec_context["__user_code__"]()
            else:
                parsed = ast.parse(code)

                if isinstance(parsed.body[-1], ast.Expr):
                    # Split: all but last, then evaluate last
                    body_except_last = parsed.body[:-1]
                    last_expr = parsed.body[-1]
                    exec(
                        compile(
                            ast.Module(body=body_except_last, type_ignores=[]),
                            "<ast>",
                            "exec",
                        ),
                        exec_context,
                    )
                    result = eval(
                        compile(ast.Expression(last_expr.value), "<ast>", "eval"),
                        exec_context,
                    )
                else:
                    exec(compile(parsed, "<ast>", "exec"), exec_context)
                    result = exec_context.get("result")
            return {
                "status": Status.SUCCESS,
                "data": ([result]),
                "message": "Execution completed.",
            }

        except SyntaxError as syntax_error:
            return {
                "status": Status.FAILED,
                "error": str(syntax_error),
                "message": "Invalid Python syntax.",
            }
        except Exception as error:
            return {
                "status": Status.FAILED,
                "error": str(error),
                "message": "Execution failed.",
            }

    def _has_top_level_return(self, code: str) -> bool:
        tree = ast.parse(code)
        for node in tree.body:
            if isinstance(node, ast.Return):
                return True
        return False

    async def download_base64(self, task_id: str, file_path: str) -> dict:
        try:
            if not os.path.isfile(file_path):
                return {
                    "status": Status.FAILED,
                    "error": "File not found",
                    "message": "The specified file does not exist.",
                }

            with open(file_path, "rb") as file:
                data = file.read()
                base64_data = base64.b64encode(data).decode("utf-8")

            return {
                "status": Status.SUCCESS,
                "data": [
                    {
                        "file_path": file_path,
                        "base64": base64_data,
                    }
                ],
                "message": "File downloaded and encoded in Base64.",
            }

        except Exception as e:
            return {
                "status": Status.FAILED,
                "error": str(e),
                "message": "Failed to download or encode the file.",
            }

    async def get_s3_urls(self, task_id: str, file_paths: str | list[str]) -> dict:
        try:
            # Support single string or JSON list string
            try:
                paths = json.loads(file_paths)
                if not isinstance(paths, list):
                    paths = [file_paths]
            except json.JSONDecodeError:
                paths = [file_paths]

            results = []

            for path_str in paths:
                path = Path(path_str)

                if not path.is_file():
                    return {
                        "status": Status.FAILED,
                        "error": "File not found",
                        "message": f"The specified file does not exist: {path_str}",
                    }

                with open(path_str, "rb") as file:
                    response = self.s3_service.upload_file(file, path_str)

                s3_url = self.s3_service.generate_presigned_url(
                    response["s3_key"],
                    self.settings.S3_PRESIGNED_URL_EXPIRATION_SECONDS,
                )

                results.append(
                    {
                        "file_path": path_str,
                        "s3_url": s3_url,
                    }
                )

            return {
                "status": Status.SUCCESS,
                "data": [results],
                "message": "Files uploaded and URLs generated.",
            }

        except Exception as e:
            return {
                "status": Status.FAILED,
                "error": str(e),
                "message": "Failed to upload file(s) or generate URL(s).",
            }

    def list_files(self, path: str = "./") -> List[str]:
        try:
            directory = Path(path).resolve(strict=False)

            if not directory.exists() or not directory.is_dir():
                return []

            return [str(f.resolve()) for f in directory.rglob("*") if f.is_file()]

        except Exception as e:
            self.logger.error(f"Error listing files in {path}: {e}")
            return []

    async def dispatch_task(
        self,
        task_type: TaskType,
        context: str,
        user_id: str,
        timeout: int = 10,
    ):
        task_id = str(uuid.uuid4())
        result_channel = f"sandbox:task:result:{task_id}"

        # Determine target server
        target_key = f"sandbox:user:{user_id}:server"
        target_server_id = self.redis.get(target_key) or self.settings.SERVER_ID

        payload = {
            "task_type": task_type.value,
            "task_id": task_id,
            "context": context,
            "user_id": user_id,
            "target_server_id": target_server_id,
        }

        self.logger.info(
            f"Server [{self.settings.SERVER_ID}] dispatching task [{task_id}] to server [{target_server_id}]"
        )

        # Subscribe to result channel
        pubsub = self.redis.pubsub()
        pubsub.subscribe(result_channel)

        result = None

        try:
            # Publish task
            self.redis.publish(self.settings.TASK_CHANNEL, json.dumps(payload))

            # Wait for result with timeout
            result = await self._wait_for_result(pubsub, result_channel, timeout)
            return result

        finally:
            # Always unsubscribe
            pubsub.unsubscribe(result_channel)
            pubsub.close()

            if result is None:
                self.logger.warning(
                    f"Server [{self.settings.SERVER_ID}] did not receive result for task [{task_id}] within timeout [{timeout}] seconds."
                )
            else:
                self.logger.info(
                    f"Server [{self.settings.SERVER_ID}] received result for task [{task_id}]."
                )

    async def _wait_for_result(self, pubsub, channel: str, timeout: int):
        loop = asyncio.get_event_loop()
        end_time = loop.time() + timeout

        while loop.time() < end_time:
            message = pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
            if message and message["type"] == "message":
                try:
                    return json.loads(message["data"])
                except Exception as e:
                    self.logger.error(f"Error parsing result message: {e}")
                    return {"status": "error", "error": f"Result parse error: {e}"}
            await asyncio.sleep(0.1)

        # raise TimeoutError(f"Timeout waiting for result on channel {channel}")
        return None

import logging
import asyncio
from datetime import datetime
from elasticsearch import AsyncElasticsearch


class ElasticsearchHandler(logging.Handler):
    def __init__(self, host: str, authorization: str, index: str):
        """
        Initialize Elasticsearch logging handler.

        Args:
            host (str): The Elasticsearch host URL.
            authorization (str): Authorization credentials for Elasticsearch.
            index (str): Prefix for the Elasticsearch index.
        """
        super().__init__()
        self.index_prefix = index
        self.host = host
        self.authorization = authorization
        self.es_client = self._create_es_client()
        self.log_queue = asyncio.Queue()
        self.task = asyncio.create_task(self._process_logs())

    def _create_es_client(self) -> AsyncElasticsearch:
        """
        Create an Elasticsearch client using AsyncElasticsearch.

        Returns:
            An instance of AsyncElasticsearch.
        """
        return AsyncElasticsearch(
            hosts=[self.host],
            basic_auth=self.authorization,
            verify_certs=False,
            ssl_show_warn=False
        )

    def emit(self, record: logging.LogRecord) -> None:
        """
        Emit a log record to Elasticsearch.

        Args:
            record: The log record to emit.
        """
        if not self.es_client:
            return
        log_entry = self.format(record)
        index_name = f"{self.index_prefix}-{datetime.utcnow().strftime('%Y.%m.%d')}"
        self.log_queue.put_nowait((index_name, log_entry, record))

    async def _process_logs(self):
        """
        Process logs from the queue and send them to Elasticsearch.
        """
        while True:
            index_name, log_entry, record = await self.log_queue.get()
            try:
                await self._send_log(index_name, log_entry, record)
            except Exception as e:
                logging.error(f"Failed to send log to Elasticsearch: {e}")
            finally:
                self.log_queue.task_done()

    async def _send_log(
        self, index_name: str, log_entry: str, record: logging.LogRecord
    ) -> None:
        """
        Send a log entry to Elasticsearch.

        Args:
            index_name: The name of the Elasticsearch index.
            log_entry: The formatted log entry.
            record: The original log record.
        """
        document = {
            "@timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        # Add statuscode if it exists
        if hasattr(record, "statuscode"):
            document["statuscode"] = record.statuscode
        # Add traceback if it exists and level is ERROR
        if record.levelname == "ERROR" and hasattr(record, "traceback"):
            document["traceback"] = record.traceback
        await self.es_client.index(index=index_name, document=document)

    # async def close(self):
    #     """
    #     Close the handler and ensure all logs are processed.
    #     """
    #     await self.log_queue.join()
    #     self.task.cancel()
    #     await self.es_client.close()
    #     super().close()

    def close(self):
        try:
            loop = asyncio.get_running_loop()
            loop.create_task(self._async_close())
        except RuntimeError:
            asyncio.run(self._async_close())
        super().close()

    async def _async_close(self):
        await self.log_queue.join()
        self.task.cancel()
        await self.es_client.close()

    def close_async(self):
        """
        Call the asynchronous close function from a synchronous context.
        """
        asyncio.run(
            self.close()
        )  # This ensures the asynchronous `close` method is awaited properly


# Override the logging shutdown method to ensure the async `close` method is called properly
def shutdown_logging(dummy=None):
    """
    Custom logging shutdown function to ensure async close methods are awaited properly.
    """
    for handler in logging.getLogger().handlers:
        if isinstance(handler, ElasticsearchHandler):
            handler.close_async()  # Ensure async close is awaited


# Register the custom shutdown process
logging.shutdown = shutdown_logging

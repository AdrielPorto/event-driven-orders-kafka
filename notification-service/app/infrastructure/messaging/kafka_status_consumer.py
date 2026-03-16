import asyncio
import json
from contextlib import suppress
from typing import Awaitable, Callable

from aiokafka import AIOKafkaConsumer


class KafkaStatusConsumer:
    def __init__(
        self,
        *,
        brokers: list[str],
        group_id: str,
        topic: str,
        message_handler: Callable[[dict], Awaitable[None]],
        logger,
    ) -> None:
        self._brokers = brokers
        self._group_id = group_id
        self._topic = topic
        self._message_handler = message_handler
        self._logger = logger
        self._consumer: AIOKafkaConsumer | None = None
        self._consume_task: asyncio.Task | None = None

    async def start(self) -> None:
        if self._consumer is not None:
            return

        self._consumer = AIOKafkaConsumer(
            self._topic,
            bootstrap_servers=self._brokers,
            group_id=self._group_id,
            auto_offset_reset="earliest",
            enable_auto_commit=True,
        )

        await self._consumer.start()
        self._consume_task = asyncio.create_task(self._consume_loop())
        self._logger.info(
            "Kafka status consumer started",
            extra={"topic": self._topic, "group_id": self._group_id},
        )

    async def stop(self) -> None:
        if self._consume_task is not None:
            self._consume_task.cancel()
            with suppress(asyncio.CancelledError):
                await self._consume_task
            self._consume_task = None

        if self._consumer is not None:
            await self._consumer.stop()
            self._consumer = None

        self._logger.info("Kafka status consumer stopped")

    async def _consume_loop(self) -> None:
        assert self._consumer is not None

        try:
            async for message in self._consumer:
                payload = self._parse_message(message.value)
                if payload is None:
                    continue
                try:
                    await self._message_handler(payload)
                except Exception:
                    self._logger.exception("Message handler failed")
        except asyncio.CancelledError:
            raise
        except Exception:
            self._logger.exception("Kafka consume loop failed")
            raise

    def _parse_message(self, raw_value: bytes) -> dict | None:
        try:
            decoded = raw_value.decode("utf-8")
            parsed = json.loads(decoded)
            if not isinstance(parsed, dict):
                raise ValueError("Expected JSON object payload")
            return parsed
        except Exception as error:
            self._logger.error(
                "Skipping invalid Kafka message",
                extra={"error": str(error)},
            )
            return None

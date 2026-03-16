from contextlib import asynccontextmanager
from inspect import isawaitable

from fastapi import FastAPI

from app.application.notification_service import NotificationService
from app.core.config import get_settings
from app.core.logger import get_logger
from app.infrastructure.email.fake_email_sender import FakeEmailSender
from app.infrastructure.email.resend_email_sender import ResendEmailSender
from app.infrastructure.messaging.kafka_status_consumer import KafkaStatusConsumer

settings = get_settings()
logger = get_logger(settings.app_name)

def _build_email_sender():
    if settings.email_provider == "resend":
        if not settings.resend_api_key:
            raise RuntimeError("RESEND_API_KEY is required when EMAIL_PROVIDER=resend")

        return ResendEmailSender(
            api_key=settings.resend_api_key,
            api_url=settings.resend_api_url,
            sender_email=settings.email_sender,
            timeout_seconds=settings.resend_timeout_seconds,
            logger=logger,
        )

    return FakeEmailSender(sender_email=settings.email_sender, logger=logger)


email_sender = _build_email_sender()
notification_service = NotificationService(email_sender=email_sender, logger=logger)
kafka_consumer = KafkaStatusConsumer(
    brokers=settings.kafka_brokers,
    group_id=settings.kafka_group_id,
    topic=settings.payment_status_topic,
    message_handler=notification_service.notify,
    logger=logger,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    await kafka_consumer.start()
    try:
        yield
    finally:
        await kafka_consumer.stop()
        close_fn = getattr(email_sender, "close", None)
        if callable(close_fn):
            maybe_coroutine = close_fn()
            if isawaitable(maybe_coroutine):
                await maybe_coroutine


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health() -> dict:
    return {
        "status": "UP",
        "service": settings.app_name,
        "topic": settings.payment_status_topic,
    }

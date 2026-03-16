import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


def _parse_brokers(value: str) -> list[str]:
    return [broker.strip() for broker in value.split(",") if broker.strip()]


@dataclass(frozen=True)
class Settings:
    app_name: str
    app_host: str
    app_port: int
    kafka_brokers: list[str]
    kafka_group_id: str
    payment_status_topic: str
    email_provider: str
    email_sender: str
    resend_api_key: str
    resend_api_url: str
    resend_timeout_seconds: int


def get_settings() -> Settings:
    return Settings(
        app_name=os.getenv("APP_NAME", "notification-service"),
        app_host=os.getenv("APP_HOST", "0.0.0.0"),
        app_port=int(os.getenv("APP_PORT", "8000")),
        kafka_brokers=_parse_brokers(
            os.getenv("KAFKA_BROKERS", os.getenv("KAFKA_BROKER", "localhost:9092"))
        ),
        kafka_group_id=os.getenv("KAFKA_GROUP_ID", "notification-consumer-group"),
        payment_status_topic=os.getenv("PAYMENT_STATUS_TOPIC", "payment-status"),
        email_provider=os.getenv("EMAIL_PROVIDER", "fake").strip().lower(),
        email_sender=os.getenv("EMAIL_SENDER", "noreply@payments.local"),
        resend_api_key=os.getenv("RESEND_API_KEY", "").strip(),
        resend_api_url=os.getenv("RESEND_API_URL", "https://api.resend.com").rstrip("/"),
        resend_timeout_seconds=int(os.getenv("RESEND_TIMEOUT_SECONDS", "10")),
    )

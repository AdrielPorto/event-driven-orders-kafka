from typing import Protocol

from app.domain.payment_status_event import (
    InvalidPaymentEventError,
    PaymentStatusEvent,
)


class EmailSender(Protocol):
    async def send_email(self, *, to_email: str, subject: str, body: str) -> None:
        ...


class NotificationService:
    def __init__(self, *, email_sender: EmailSender, logger) -> None:
        self._email_sender = email_sender
        self._logger = logger

    async def notify(self, payload: dict) -> None:
        try:
            event = PaymentStatusEvent.from_payload(payload)
        except InvalidPaymentEventError as error:
            self._logger.error("Invalid payment status payload", extra={"error": str(error)})
            return

        subject, body = self._build_email_content(event)
        try:
            await self._email_sender.send_email(
                to_email=event.customer_email,
                subject=subject,
                body=body,
            )
            self._logger.info(
                "Notification sent",
                extra={
                    "order_id": event.order_id,
                    "status": event.status,
                    "email": event.customer_email,
                },
            )
        except Exception as error:
            self._logger.error(
                "Failed to send notification",
                extra={
                    "order_id": event.order_id,
                    "status": event.status,
                    "email": event.customer_email,
                    "error": str(error),
                },
            )

    def _build_email_content(self, event: PaymentStatusEvent) -> tuple[str, str]:
        if event.status == "APPROVED":
            return (
                f"Payment approved for order {event.order_id}",
                (
                    f"Hello,\n\nYour payment for order {event.order_id} was approved."
                    "\nThank you for your purchase."
                ),
            )

        return (
            f"Payment update for order {event.order_id}",
            (
                f"Hello,\n\nYour payment for order {event.order_id} was processed with"
                f" status: {event.status}."
            ),
        )

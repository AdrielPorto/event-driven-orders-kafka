import asyncio


class FakeEmailSender:
    def __init__(self, *, sender_email: str, logger) -> None:
        self._sender_email = sender_email
        self._logger = logger

    async def send_email(self, *, to_email: str, subject: str, body: str) -> None:
        # Simulates network/API delay of an email provider.
        await asyncio.sleep(0.4)
        self._logger.info(
            "Simulated email dispatch",
            extra={
                "from_email": self._sender_email,
                "to_email": to_email,
                "subject": subject,
                "body_preview": body[:80],
            },
        )

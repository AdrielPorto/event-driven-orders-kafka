import httpx


class ResendEmailSender:
    def __init__(
        self,
        *,
        api_key: str,
        api_url: str,
        sender_email: str,
        timeout_seconds: int,
        logger,
    ) -> None:
        self._sender_email = sender_email
        self._logger = logger
        self._client = httpx.AsyncClient(
            base_url=api_url,
            timeout=timeout_seconds,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
        )

    async def send_email(self, *, to_email: str, subject: str, body: str) -> None:
        payload = {
            "from": self._sender_email,
            "to": [to_email],
            "subject": subject,
            "text": body,
        }

        response = await self._client.post("/emails", json=payload)
        if response.status_code >= 400:
            raise RuntimeError(
                f"Resend API request failed ({response.status_code}): {response.text}"
            )

        response_data = response.json()
        self._logger.info(
            "Resend email dispatched",
            extra={
                "to_email": to_email,
                "subject": subject,
                "email_id": response_data.get("id"),
            },
        )

    async def close(self) -> None:
        await self._client.aclose()

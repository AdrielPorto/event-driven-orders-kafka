from dataclasses import dataclass


class InvalidPaymentEventError(ValueError):
    pass


@dataclass(frozen=True)
class PaymentStatusEvent:
    order_id: str
    status: str
    customer_email: str

    @classmethod
    def from_payload(cls, payload: dict) -> "PaymentStatusEvent":
        order_id = payload.get("orderId") or payload.get("order_id")
        if not order_id:
            raise InvalidPaymentEventError("Missing orderId in payment status message")

        status = str(payload.get("status", "")).strip().upper()
        if not status:
            raise InvalidPaymentEventError("Missing status in payment status message")

        customer_email = payload.get("customerEmail") or payload.get(
            "customer_email", "customer@example.com"
        )

        return cls(
            order_id=str(order_id),
            status=status,
            customer_email=str(customer_email),
        )

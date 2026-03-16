# Notification Service

FastAPI microservice that consumes final payment status events from Kafka and simulates email notifications.

## Run

```bash
cd notification-service
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Environment Variables

Use `.env.example` as reference:

- `KAFKA_BROKERS`: Kafka bootstrap servers (comma-separated)
- `KAFKA_GROUP_ID`: Consumer group id
- `PAYMENT_STATUS_TOPIC`: Final status topic (default: `payment-status`)
- `EMAIL_PROVIDER`: `fake` or `resend`
- `EMAIL_SENDER`: Sender address (`onboarding@resend.dev` for Resend sandbox)
- `RESEND_API_KEY`: Required when `EMAIL_PROVIDER=resend`
- `RESEND_API_URL`: Resend API URL (default `https://api.resend.com`)
- `RESEND_TIMEOUT_SECONDS`: HTTP timeout

## Health Check

`GET /health`

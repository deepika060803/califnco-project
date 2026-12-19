import hmac
import hashlib
import razorpay
from config.settings import settings


def get_razorpay_client() -> razorpay.Client:
    if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
        raise ValueError("Missing RAZORPAY_KEY_ID or RAZORPAY_KEY_SECRET in .env")
    return razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


def create_test_order(amount_inr: float, receipt: str) -> dict:
    client = get_razorpay_client()
    payload = {
        "amount": int(round(amount_inr * 100)),  # INR to paise
        "currency": "INR",
        "receipt": receipt,
        "payment_capture": 1,
    }
    return client.order.create(data=payload)


def verify_payment_signature(order_id: str, payment_id: str, signature: str) -> bool:
    body = f"{order_id}|{payment_id}".encode("utf-8")
    expected = hmac.new(
        settings.RAZORPAY_KEY_SECRET.encode("utf-8"),
        body,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)
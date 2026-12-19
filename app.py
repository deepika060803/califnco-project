from datetime import datetime, timezone
from flask import Flask, jsonify, render_template, request
from config.settings import settings
from services.firebase_service import get_firestore_client
from services.razorpay_service import create_test_order, verify_payment_signature

app = Flask(__name__)
app.secret_key = settings.FLASK_SECRET_KEY


@app.get("/")
def home():
    return render_template("index.html", razorpay_key_id=settings.RAZORPAY_KEY_ID)


@app.get("/api/products")
def list_products():
    db = get_firestore_client()
    docs = db.collection("products").stream()
    items = [{"id": d.id, **d.to_dict()} for d in docs]
    return jsonify({"products": items})


@app.post("/api/orders/create")
def create_order():
    data = request.get_json(force=True) or {}
    user_id = data.get("userId", "demo_user_1")
    product_id = data.get("productId", "prod_ro_1")
    amount = float(data.get("amount", 499))

    db = get_firestore_client()
    receipt = f"califnco_{int(datetime.now(timezone.utc).timestamp())}"
    rzp_order = create_test_order(amount_inr=amount, receipt=receipt)

    order_ref = db.collection("orders").document()
    order_doc = {
        "userId": user_id,
        "productId": product_id,
        "amount": amount,
        "currency": "INR",
        "razorpayOrderId": rzp_order["id"],
        "paymentStatus": "CREATED",
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    order_ref.set(order_doc)

    return jsonify({"orderId": order_ref.id, "razorpayOrder": rzp_order})


@app.post("/api/orders/verify")
def verify_order():
    data = request.get_json(force=True) or {}
    order_id = data.get("orderId", "")
    rzp_order_id = data.get("razorpay_order_id", "")
    rzp_payment_id = data.get("razorpay_payment_id", "")
    rzp_signature = data.get("razorpay_signature", "")

    valid = verify_payment_signature(rzp_order_id, rzp_payment_id, rzp_signature)
    db = get_firestore_client()
    if order_id:
        db.collection("orders").document(order_id).set(
            {
                "razorpayPaymentId": rzp_payment_id,
                "paymentStatus": "PAID_TEST" if valid else "FAILED_SIGNATURE",
            },
            merge=True,
        )

    return jsonify({"verified": valid}), (200 if valid else 400)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
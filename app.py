from datetime import datetime, timezone
from flask import jsonify, request
from services.firebase_service import get_firestore_client
from services.razorpay_service import verify_payment_signature


@app.post("/api/payments/verify")
def verify_razorpay_payment():
    data = request.get_json(silent=True) or {}

    order_doc_id = (data.get("order_doc_id") or "").strip()
    razorpay_order_id = (data.get("razorpay_order_id") or "").strip()
    razorpay_payment_id = (data.get("razorpay_payment_id") or "").strip()
    razorpay_signature = (data.get("razorpay_signature") or "").strip()

    if not all([order_doc_id, razorpay_order_id, razorpay_payment_id, razorpay_signature]):
        return jsonify({"error": "Missing required payment verification fields"}), 400

    is_valid = verify_payment_signature(
        order_id=razorpay_order_id,
        payment_id=razorpay_payment_id,
        signature=razorpay_signature,
    )
    if not is_valid:
        return jsonify({"error": "Invalid Razorpay payment signature"}), 400

    db = get_firestore_client()
    order_ref = db.collection("orders").document(order_doc_id)
    snap = order_ref.get()
    if not snap.exists:
        return jsonify({"error": "Order document not found"}), 404

    verified_at = datetime.now(timezone.utc).isoformat()
    order_ref.update(
        {
            "paymentStatus": "PAID",
            "razorpayOrderId": razorpay_order_id,
            "razorpayPaymentId": razorpay_payment_id,
            "razorpaySignature": razorpay_signature,
            "verifiedAt": verified_at,
        }
    )

    return jsonify(
        {
            "status": "verified",
            "order_doc_id": order_doc_id,
            "paymentStatus": "PAID",
            "verifiedAt": verified_at,
        }
    ), 200
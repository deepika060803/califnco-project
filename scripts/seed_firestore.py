from datetime import datetime, timezone
from services.firebase_service import get_firestore_client

CATEGORY_IMAGES = {
    "purifiers": "https://i.ibb.co/Z7Rpmsn/p.jpg",
    "dispensers": "https://i.ibb.co/FkrgKg2z/dis.jpg",
    "pumps": "https://i.ibb.co/fYLyfTXF/booster.jpg",
    "filters": "https://i.ibb.co/VWczyx0m/filter.jpg",
    "spares": "https://i.ibb.co/PsHGKsXg/spare.jpg",
}


def seed():
    db = get_firestore_client()
    now = datetime.now(timezone.utc).isoformat()

    db.collection("users").document("demo_user_1").set(
        {"name": "Demo Customer", "role": "customer", "city": "Chennai", "createdAt": now},
        merge=True,
    )

    products = [
        ("prod_ro_1", "RO Water Purifier", "purifiers", 12999, CATEGORY_IMAGES["purifiers"]),
        ("prod_disp_1", "Hot & Cold Dispenser", "dispensers", 8499, CATEGORY_IMAGES["dispensers"]),
        ("prod_pump_1", "Booster Pump 100GPD", "pumps", 1899, CATEGORY_IMAGES["pumps"]),
        ("prod_filt_1", "Sediment + Carbon Filter Set", "filters", 1299, CATEGORY_IMAGES["filters"]),
        ("prod_spare_1", "Solenoid Valve Spare", "spares", 599, CATEGORY_IMAGES["spares"]),
    ]
    for doc_id, title, category, price, image_url in products:
        db.collection("products").document(doc_id).set(
            {
                "title": title,
                "category": category,
                "price": price,
                "imageUrl": image_url,
                "active": True,
                "createdAt": now,
            },
            merge=True,
        )

    db.collection("services").document("srv_install_1").set(
        {"title": "Purifier Installation & Demo", "price": 499, "status": "available", "createdAt": now},
        merge=True,
    )

    db.collection("orders").document("ord_sample_1").set(
        {
            "userId": "demo_user_1",
            "items": [{"productId": "prod_ro_1", "qty": 1, "price": 12999}],
            "amount": 12999,
            "currency": "INR",
            "paymentStatus": "PENDING_TEST",
            "createdAt": now,
        },
        merge=True,
    )

    print("Seeded users, products, services, and orders in Firestore.")


if __name__ == "__main__":
    seed()
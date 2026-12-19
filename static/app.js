const rzpKey = document.body.dataset.rzpKey;

async function loadCatalog() {
  const res = await fetch("/api/products");
  const data = await res.json();
  const container = document.getElementById("catalog");
  container.innerHTML = "";

  (data.products || []).forEach((p) => {
    const card = document.createElement("div");
    card.style.marginBottom = "16px";
    card.innerHTML = `
      <img src="${p.imageUrl || ""}" alt="${p.title}" width="120" />
      <h3>${p.title} — ₹${p.price}</h3>
      <button data-id="${p.id}" data-price="${p.price}">Pay (Test Mode)</button>
    `;
    card.querySelector("button").addEventListener("click", () => startCheckout(p));
    container.appendChild(card);
  });
}

async function startCheckout(product) {
  const res = await fetch("/api/orders/create", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ productId: product.id, amount: product.price }),
  });
  const payload = await res.json();
  const rzpOrder = payload.razorpayOrder;

  const options = {
    key: rzpKey,
    amount: rzpOrder.amount,
    currency: rzpOrder.currency,
    name: "Califnco",
    description: product.title,
    order_id: rzpOrder.id,
    handler: async function (response) {
      const verifyRes = await fetch("/api/orders/verify", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          orderId: payload.orderId,
          ...response,
        }),
      });
      const result = await verifyRes.json();
      alert(result.verified ? "Test payment verified!" : "Signature check failed.");
    },
  };

  new Razorpay(options).open();
}

loadCatalog();
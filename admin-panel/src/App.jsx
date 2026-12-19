import { useEffect, useState } from "react";
import { collection, onSnapshot, doc, updateDoc } from "firebase/firestore";
import { db } from "./firebase";

const byNewest = (a, b) => String(b.createdAt || "").localeCompare(String(a.createdAt || ""));

export default function App() {
  const [tab, setTab] = useState("orders");
  const [orders, setOrders] = useState([]);
  const [dealers, setDealers] = useState([]);
  const [services, setServices] = useState([]);

  useEffect(() => {
    const unsubOrders = onSnapshot(collection(db, "orders"), (snap) =>
      setOrders(snap.docs.map((d) => ({ id: d.id, ...d.data() })).sort(byNewest))
    );
    const unsubUsers = onSnapshot(collection(db, "users"), (snap) =>
      setDealers(
        snap.docs.map((d) => ({ id: d.id, ...d.data() })).filter((u) => u.role === "Dealer")
      )
    );
    const unsubServices = onSnapshot(collection(db, "services"), (snap) =>
      setServices(snap.docs.map((d) => ({ id: d.id, ...d.data() })).sort(byNewest))
    );
    return () => {
      unsubOrders();
      unsubUsers();
      unsubServices();
    };
  }, []);

  const setOrderStatus = (id, status) => updateDoc(doc(db, "orders", id), { status });
  const setDealerApproval = (id, dealerApproved) =>
    updateDoc(doc(db, "users", id), { dealerApproved });
  const setServiceStatus = (id, status) => updateDoc(doc(db, "services", id), { status });

  const counts = { orders: orders.length, dealers: dealers.length, services: services.length };

  return (
    <div style={{ fontFamily: "system-ui, sans-serif", maxWidth: 1100, margin: "0 auto", padding: 20 }}>
      <h1>Califnco Admin Panel</h1>

      <div style={{ display: "flex", gap: 10, marginBottom: 20 }}>
        {["orders", "dealers", "services"].map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            style={{
              padding: "8px 16px",
              border: "none",
              borderRadius: 6,
              cursor: "pointer",
              background: tab === t ? "#0f172a" : "#e2e8f0",
              color: tab === t ? "#fff" : "#000",
            }}
          >
            {t.toUpperCase()} ({counts[t]})
          </button>
        ))}
      </div>

      {tab === "orders" && (
        <table border="1" cellPadding="8" style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr>
              <th>Order ID</th><th>Role</th><th>Total</th><th>Address</th>
              <th>Payment</th><th>Status</th><th>Update</th>
            </tr>
          </thead>
          <tbody>
            {orders.map((o) => (
              <tr key={o.id}>
                <td><code>{o.orderId || o.id}</code></td>
                <td>{o.userRole || "-"}</td>
                <td>₹{o.totalAmount ?? o.amount}</td>
                <td>{o.address || "-"}</td>
                <td>{o.paymentId || o.paymentStatus || "-"}</td>
                <td><strong>{o.status || "Placed"}</strong></td>
                <td>
                  <select value={o.status || "Placed"} onChange={(e) => setOrderStatus(o.id, e.target.value)}>
                    <option>Placed</option>
                    <option>Processing</option>
                    <option>Delivered</option>
                  </select>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {tab === "dealers" && (
        <table border="1" cellPadding="8" style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr><th>Name</th><th>Email</th><th>Phone</th><th>Status</th><th>Action</th></tr>
          </thead>
          <tbody>
            {dealers.map((d) => (
              <tr key={d.id}>
                <td>{d.name}</td>
                <td>{d.email}</td>
                <td>{d.phone}</td>
                <td>{d.dealerApproved ? "Approved" : "Pending / Rejected"}</td>
                <td>
                  <button onClick={() => setDealerApproval(d.id, true)}>Approve</button>{" "}
                  <button onClick={() => setDealerApproval(d.id, false)}>Reject</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {tab === "services" && (
        <table border="1" cellPadding="8" style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr><th>User</th><th>Product</th><th>Issue</th><th>Date</th><th>Status</th><th>Action</th></tr>
          </thead>
          <tbody>
            {services.map((s) => (
              <tr key={s.id}>
                <td>{s.userEmail || "-"}</td>
                <td>{s.productName || s.title}</td>
                <td>{s.issue || "-"}</td>
                <td>{s.preferredDate || "-"}</td>
                <td>{s.status}</td>
                <td><button onClick={() => setServiceStatus(s.id, "Resolved")}>Mark Resolved</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
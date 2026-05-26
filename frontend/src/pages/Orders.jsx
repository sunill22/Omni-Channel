import React, { useEffect, useState } from "react";
import API from "../api";

import {
  BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid,
  LineChart, Line,
  PieChart, Pie, Cell, Legend
} from "recharts";

const Orders = () => {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeChart, setActiveChart] = useState("bar");
  const [selectedPlatform, setSelectedPlatform] = useState("all");
  const [timeView, setTimeView] = useState("day");

  // ✅ FIXED (only one)
  const [selectedOrder, setSelectedOrder] = useState(null);

  const buttonStyle = (active) => ({
    padding: "8px 14px",
    borderRadius: "8px",
    border: "none",
    cursor: "pointer",
    background: active ? "#007bff" : "#e0e0e0",
    color: active ? "#fff" : "#000",
    fontWeight: "bold",
    transition: "0.2s ease"
  });

  // ================= FETCH =================
  const fetchOrders = async () => {
    try {
      const res = await API.get("/orders/all");

      if (Array.isArray(res.data)) {
        setOrders(res.data);
      } else {
        setOrders([]);
      }

      setLoading(false);
    } catch (err) {
      console.error(err);
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOrders();
    const interval = setInterval(fetchOrders, 5000);
    return () => clearInterval(interval);
  }, []);

  // ================= FILTER =================
  const filteredOrders =
    selectedPlatform === "all"
      ? orders
      : orders.filter(
          (o) =>
            o.platform?.toLowerCase() === selectedPlatform.toLowerCase()
        );

  // ================= SUMMARY =================
  const totalOrders = filteredOrders.length;

  const totalRevenue = filteredOrders
    .filter(o => o.status === "paid")
    .reduce((sum, o) => sum + (o.total_price || 0), 0);

  const confirmedOrders = filteredOrders.filter(o => o.status === "confirmed").length;
  const paidOrders = filteredOrders.filter(o => o.status === "paid").length;
  const cancelledOrders = filteredOrders.filter(o => o.status === "cancelled").length;
  const refundedOrders = filteredOrders.filter(o => o.status === "refunded").length;

  const cardStyle = {
    background: "#fff",
    padding: "20px",
    borderRadius: "12px",
    minWidth: "220px",
    textAlign: "center",
    boxShadow: "0 4px 12px rgba(0,0,0,0.08)"
  };

  // ================= BAR =================
  const productMap = {};
  filteredOrders.forEach((o) => {
    if (!productMap[o.product_name]) productMap[o.product_name] = 0;
    productMap[o.product_name] += o.quantity || 1;
  });

  const barData = Object.keys(productMap).map((key) => ({
    name: key,
    orders: productMap[key],
  }));

  // ================= TIME LOGIC =================
  const now = new Date();

  const dayMap = {};
  for (let i = 1; i <= 31; i++) dayMap[i] = 0;

  const monthMap = {};
  for (let i = 0; i < 12; i++) {
    const m = new Date(0, i).toLocaleString("default", { month: "short" });
    monthMap[m] = 0;
  }

  const yearMap = {};
  for (let i = 0; i < 5; i++) {
    const y = now.getFullYear() - i;
    yearMap[y] = 0;
  }

  filteredOrders.forEach((o) => {
    if (!o.created_at) return;

    const d = new Date(o.created_at);

    const day = d.getDate();
    const month = d.toLocaleString("default", { month: "short" });
    const year = d.getFullYear();

    if (dayMap[day] !== undefined) dayMap[day]++;
    if (monthMap[month] !== undefined) monthMap[month]++;
    if (yearMap[year] !== undefined) yearMap[year]++;
  });

  const dayData = Object.keys(dayMap).map((d) => ({ date: d, orders: dayMap[d] }));
  const monthData = Object.keys(monthMap).map((m) => ({ date: m, orders: monthMap[m] }));
  const yearData = Object.keys(yearMap).map((y) => ({ date: y, orders: yearMap[y] }));

  // ================= PIE =================
  const statusData = [
    { name: "Confirmed", value: confirmedOrders },
    { name: "Paid", value: paidOrders },
    { name: "Cancelled", value: cancelledOrders },
    { name: "Refunded", value: refundedOrders },
  ];

  const COLORS = ["#28a745", "#007bff", "#dc3545", "#6c757d"];

  return (
    <div style={{ padding: "30px", background: "#f5f6f8", minHeight: "100vh" }}>
      <h2 style={{ marginBottom: "20px", textAlign: "center" }}>
        🧾 Orders
      </h2>

      {/* PLATFORM FILTER */}
      <div style={{ display: "flex", gap: "10px", marginBottom: "20px" }}>
        <button style={buttonStyle(selectedPlatform === "all")} onClick={() => setSelectedPlatform("all")}>🌐 All</button>
        <button style={buttonStyle(selectedPlatform === "shopify")} onClick={() => setSelectedPlatform("shopify")}>🛒 Shopify</button>
        <button style={buttonStyle(selectedPlatform === "telegram")} onClick={() => setSelectedPlatform("telegram")}>📱 Telegram</button>
        <button style={buttonStyle(selectedPlatform === "facebook")} onClick={() => setSelectedPlatform("facebook")}>📘 Facebook</button>
      </div>

      {/* SUMMARY */}
      <div style={{ display: "flex", gap: "15px", marginBottom: "20px" }}>
        <div style={cardStyle}>
          <h4>Total Orders</h4>
          <p>{totalOrders}</p>
        </div>
        <div style={cardStyle}>
          <h4>Total Revenue</h4>
          <p>₹{totalRevenue}</p>
        </div>
      </div>

      {/* CHART TYPE */}
      <div style={{ display: "flex", gap: "10px", marginBottom: "10px" }}>
        <button style={buttonStyle(activeChart === "bar")} onClick={() => setActiveChart("bar")}>📊</button>
        <button style={buttonStyle(activeChart === "line")} onClick={() => setActiveChart("line")}>📈</button>
        <button style={buttonStyle(activeChart === "pie")} onClick={() => setActiveChart("pie")}>🥧</button>
      </div>

      {/* TIME FILTER */}
      {activeChart === "line" && (
        <div style={{
          display: "flex",
          gap: "10px",
          marginBottom: "20px",
          justifyContent: "center",
          background: "#fff",
          padding: "10px",
          borderRadius: "10px",
          width: "fit-content",
          marginInline: "auto"
        }}>
          <button style={buttonStyle(timeView === "day")} onClick={() => setTimeView("day")}>📅 Day</button>
          <button style={buttonStyle(timeView === "month")} onClick={() => setTimeView("month")}>🗓️ Month</button>
          <button style={buttonStyle(timeView === "year")} onClick={() => setTimeView("year")}>📆 Year</button>
        </div>
      )}

      {/* CHART */}
      <div style={{
        background: "#fff",
        padding: "20px",
        borderRadius: "12px",
        boxShadow: "0 4px 12px rgba(0,0,0,0.08)"
      }}>
        {activeChart === "bar" && (
          <BarChart width={700} height={300} data={barData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="orders" />
          </BarChart>
        )}

        {activeChart === "line" && (
          <LineChart width={600} height={300} data={
            timeView === "day"
              ? dayData
              : timeView === "month"
              ? monthData
              : yearData
          }>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip />
            <Line type="monotone" dataKey="orders" />
          </LineChart>
        )}

        {activeChart === "pie" && (
          <PieChart width={600} height={300}>
            <Pie data={statusData} dataKey="value" outerRadius={100}>
              {statusData.map((entry, index) => (
                <Cell key={index} fill={COLORS[index]} />
              ))}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        )}
      </div>

      {/* TABLE */}
      {loading ? (
        <p>Loading...</p>
      ) : (
        <div style={{ background: "#fff", padding: "20px", marginTop: "20px", borderRadius: "10px" }}>
          <table style={{ width: "100%" }}>
            <thead>
              <tr>
                <th>ID</th>
                <th>Product</th>
                <th>Customer</th>
                <th>Total</th>
                <th>Order Status</th>
                <th>Payment Status</th>
                <th>Platform</th>
              </tr>
            </thead>

            <tbody>
              {filteredOrders.map((o) => (
                <tr key={o.id} onClick={() => setSelectedOrder(o)} style={{ cursor: "pointer" }}>
                  <td>{o.id}</td>
                  <td>{o.product_name}</td>
                  <td>{o.customer_name || "N/A"}</td>
                  <td>₹{o.total_price}</td>

                  <td style={{
                    color:
                      o.status === "cancelled" ? "red" :
                      o.status === "paid" ? "green" :
                      o.status === "refunded" ? "gray" :
                      "orange"
                  }}>
                    {o.status}
                  </td>

                  <td>{o.payment_status}</td>
                  <td>{o.platform}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* MODAL */}
      {selectedOrder && (
        <div
          onClick={() => setSelectedOrder(null)}
          style={{
            position: "fixed",
            top: 0,
            left: 0,
            width: "100%",
            height: "100%",
            background: "rgba(0,0,0,0.5)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            zIndex: 999
          }}
        >
          <div
            onClick={(e) => e.stopPropagation()}
            style={{
              background: "#fff",
              padding: "25px",
              borderRadius: "12px",
              width: "400px",
              maxHeight: "80vh",
              overflowY: "auto"
            }}
          >
            <h3>🧾 Order Details</h3>

            <p><b>ID:</b> {selectedOrder.id}</p>
            <p><b>Platform:</b> {selectedOrder.platform}</p>
            <p><b>Product:</b> {selectedOrder.product_name}</p>
            <p><b>Variant:</b> {selectedOrder.variant_name}</p>
            <p><b>Quantity:</b> {selectedOrder.quantity}</p>
            <p><b>Total:</b> ₹{selectedOrder.total_price}</p>
            <p><b>Status:</b> {selectedOrder.status}</p>
            <p><b>Payment:</b> {selectedOrder.payment_status}</p>
            <p><b>Customer:</b> {selectedOrder.customer_name}</p>
            <p><b>Email:</b> {selectedOrder.customer_email}</p>
            <p><b>Date:</b> {new Date(selectedOrder.created_at).toLocaleString()}</p>

            <button onClick={() => setSelectedOrder(null)}>Close</button>
          </div>
        </div>
      )}
    </div>
  );
};

export default Orders;
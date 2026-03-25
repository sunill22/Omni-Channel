import React, { useEffect, useState } from "react";
import "./dashboard.css";

const Dashboard = () => {
  const [user, setUser] = useState(null);
  const [productCount, setProductCount] = useState(0);

  useEffect(() => {
    const storedUser = localStorage.getItem("user");
    const token = localStorage.getItem("token");

    if (storedUser) {
      setUser(JSON.parse(storedUser));
    }

    if (token) {
      fetchProductCount(token);
    }
  }, []);

  // ============================
  // FETCH PRODUCT COUNT
  // ============================
  const fetchProductCount = async (token) => {
    try {
      const response = await fetch("http://localhost:8000/products", {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      if (!response.ok) {
        throw new Error("Failed to fetch products");
      }

      const data = await response.json();
      setProductCount(data.length);
    } catch (error) {
      console.error("Error fetching product count:", error);
    }
  };

  return (
    <div className="dashboard">
      <div className="dashboard-content">
        <h2>Welcome back, {user?.name} 👋</h2>
        <p>Here’s what’s happening with your account today.</p>

        <div className="card-container">

          <div className="dashboard-card">
            <h4>Total Orders</h4>
            <p>120</p>
          </div>

          <div className="dashboard-card">
            <h4>Total Revenue</h4>
            <p>₹ 45,000</p>
          </div>

          <div className="dashboard-card">
            <h4>Active Products</h4>
            <p>{productCount}</p>
          </div>

          <div className="dashboard-card">
            <h4>New Messages</h4>
            <p>5</p>
          </div>

        </div>
      </div>
    </div>
  );
};

export default Dashboard;
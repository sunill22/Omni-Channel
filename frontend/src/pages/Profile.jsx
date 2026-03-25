import React from "react";
import { useNavigate } from "react-router-dom";
import "./Profile.css";

const Profile = () => {
  const navigate = useNavigate();

  // Get phone from localStorage
  const phone = localStorage.getItem("userPhone") || "+91XXXXXXXXXX";

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("userPhone");
    navigate("/login");
  };

  return (
    <div className="profile-container">

      {/* ================= HEADER ================= */}
      <div className="profile-header">
        <h2>ACCOUNT</h2>
      </div>

      {/* ================= USER CARD ================= */}
      <div className="user-card">
        <div className="avatar">
          {phone.charAt(3) || "U"}
        </div>
        <div className="user-info">
          <h3>{phone}</h3>
          <p className="sub-text">Manage your account</p>
        </div>
      </div>

      {/* ================= QUICK OPTIONS ================= */}
      <div className="quick-options">
        <div className="option-box">📞 Help Centre</div>
        <div className="option-box">🌐 Change Language</div>
      </div>

      {/* ================= MY PAYMENTS ================= */}
      <div className="section">
        <h4>My Payments</h4>
        <div className="list-item">💳 Bank & UPI Details</div>
        <div className="list-item">💰 Payment & Refund</div>
      </div>

      {/* ================= MY ACTIVITY ================= */}
      <div className="section">
        <h4>My Activity</h4>
        <div className="list-item">❤️ Wishlisted Products</div>
        <div className="list-item">🔗 Shared Products</div>
        <div className="list-item">🏪 Followed Shops</div>
      </div>

      {/* ================= OTHERS ================= */}
      <div className="section">
        <h4>Others</h4>
        <div className="list-item">💵 Wallet Balance ₹0</div>
        <div className="list-item">📦 Become a Supplier</div>
      </div>

      {/* ================= LOGOUT ================= */}
      <div className="logout-section">
        <button onClick={handleLogout} className="logout-btn">
          Logout
        </button>
      </div>

    </div>
  );
};

export default Profile;
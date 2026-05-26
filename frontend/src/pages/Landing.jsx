import { useNavigate } from "react-router-dom";
import "./Landing.css";

function Landing() {
  const navigate = useNavigate();

  return (
    <div>

      {/* HEADER */}
      <div className="header">
        <h2>ShreSun</h2>
        <div className="nav-links">
          <span onClick={() => navigate("/dashboard")}>Dashboard</span>
          <span>Orders</span>
          <span>Inventory</span>
          <span>Analytics</span>
        </div>
      </div>

      {/* HERO SECTION */}
      <div className="hero">
        <h1>One Login for All Modules</h1>
        <p>
          Manage Orders, Inventory, Shipping & Analytics from one platform
        </p>

        <button onClick={() => navigate("/login")}>
          Sign Up / Login
        </button>
      </div>

      {/* FEATURES */}
      <div className="features">
        <h2>15+ Premium Modules Included</h2>

        <div className="grid">
          <div className="card">Order Fulfillment</div>
          <div className="card">Inventory Forecasting</div>
          <div className="card">Marketplace Orders</div>
          <div className="card">Shipping Integration</div>
          <div className="card">Analytics Reporting</div>
          <div className="card">Marketing Tools</div>
        </div>
      </div>

    </div>
  );
}

export default Landing;
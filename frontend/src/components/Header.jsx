import React, { useState, useEffect } from "react";
import { Link, useNavigate, useLocation } from "react-router-dom";
import logo from "../assets/logo.png";
import "./Header.css";

const Header = () => {
  const [user, setUser] = useState(null);
  const [showDropdown, setShowDropdown] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    const storedUser = localStorage.getItem("user");
    if (storedUser) {
      setUser(JSON.parse(storedUser));
    } else {
      setUser(null);
    }
  }, [location]);

  const handleLogout = () => {
    localStorage.removeItem("user");
    localStorage.removeItem("token");
    setUser(null);
    navigate("/login", { replace: true });
  };

  return (
    <nav className="header bg-white shadow-sm px-4 d-flex justify-content-between align-items-center">
      
      {/* LEFT SIDE → Logo */}
      <Link
        className="header-brand d-flex align-items-center fw-bold text-primary"
        to={user ? "/dashboard" : "/login"}
      >
        <img src={logo} alt="Logo" width="50" height="50" className="me-2" />
        ShreSun
      </Link>

      {/* RIGHT SIDE */}
      <div className="nav-right d-flex align-items-center">

        {/* Profile Section */}
        {user ? (
          <div
            className="profile-wrapper"
            onClick={() => setShowDropdown(!showDropdown)}
          >
            <div className="profile-circle">
              {user?.name?.charAt(0)?.toUpperCase() || "U"}
            </div>

            {showDropdown && (
              <div className="dropdown">
                <Link to="/profile" className="dropdown-item-link">
                  Profile
                </Link>
                <hr className="dropdown-divider" />
                <button
                  className="logout-button-style"
                  onClick={handleLogout}
                >
                  Logout
                </button>
              </div>
            )}
          </div>
        ) : (
          <>
            <Link to="/login" className="btn btn-outline-primary me-2">
              Login
            </Link>
            <Link to="/signup" className="btn btn-primary">
              Sign Up
            </Link>
          </>
        )}
      </div>
    </nav>
  );
};

export default Header;
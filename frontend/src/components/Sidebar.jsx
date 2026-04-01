import React from "react";
import { Link, useLocation } from "react-router-dom";
import "./Sidebar.css";

const Sidebar = () => {
  const location = useLocation();

  // ================= SAFE USER PARSE =================
  let user = null;
  try {
    user = JSON.parse(localStorage.getItem("user"));
  } catch {
    localStorage.removeItem("user");
  }

  const role = user?.role || "USER";

  // ================= MENU ITEMS =================
  const menuItems = [
    { name: "Dashboard", path: "/dashboard", roles: ["USER", "ADMIN", "SUPER_ADMIN"] },
    { name: "Products", path: "/products", roles: ["USER", "ADMIN", "SUPER_ADMIN"] },
    { name: "Orders", path: "/orders", roles: ["ADMIN", "SUPER_ADMIN"] },
    { name: "Inventory", path: "/inventory", roles: ["ADMIN", "SUPER_ADMIN"] },
    { name: "Categories", path: "/categories", roles: ["ADMIN", "SUPER_ADMIN"] },
    { name: "Customers", path: "/customers", roles: ["ADMIN", "SUPER_ADMIN"] },

    // ✅ PLATFORM SYNC
    { name: "Platform Sync", path: "/platform-sync", roles: ["ADMIN", "SUPER_ADMIN"] },

    // ✅ NEW: PUBLISH STATUS (ADDED ONLY THIS)
    { name: "Publish Status", path: "/publish-status", roles: ["ADMIN", "SUPER_ADMIN"] }
  ];

  // ================= ACTIVE CHECK =================
  const isActive = (path) => {
    return location.pathname === path || location.pathname.startsWith(path + "/");
  };

  return (
    <div className="sidebar">
      <h3 className="sidebar-logo">ShreSun</h3>

      <ul className="sidebar-menu">
        {menuItems
          .filter((item) => item.roles.includes(role))
          .map((item) => (
            <li
              key={item.path}
              className={isActive(item.path) ? "active" : ""}
            >
              <Link to={item.path}>{item.name}</Link>
            </li>
          ))}
      </ul>
    </div>
  );
};

export default Sidebar;
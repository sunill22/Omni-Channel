import React from "react";
import { Navigate } from "react-router-dom";

const ProtectedRoute = ({ children, allowedRoles }) => {
  const token = localStorage.getItem("token");

  let user = null;
  try {
    user = JSON.parse(localStorage.getItem("user"));
  } catch {
    user = null;
  }

  console.log("🔐 ProtectedRoute Check:", { token, user });

  // ✅ AUTH CHECK
  if (!token || token === "undefined" || token === "null" || !user) {
    console.log("❌ Not Authenticated");
    return <Navigate to="/login" replace />;
  }

  // ✅ ROLE CHECK (🔥 FIXED)
  if (
    allowedRoles &&
    !allowedRoles.includes(user.role?.toUpperCase())
  ) {
    console.log("❌ Role Not Allowed:", user.role);
    return <Navigate to="/" replace />;
  }

  console.log("✅ Access Granted");
  return children;
};

export default ProtectedRoute;
import React from "react";
import { Navigate } from "react-router-dom";

const ProtectedRoute = ({ children, allowedRoles }) => {
  const token = localStorage.getItem("token");
  const user = JSON.parse(localStorage.getItem("user"));

  // =========================
  // CHECK TOKEN
  // =========================
  if (!token || token === "undefined" || token === "null") {
    return <Navigate to="/login" replace />;
  }

  // =========================
  // CHECK USER DATA
  // =========================
  if (!user) {
    return <Navigate to="/login" replace />;
  }

  // =========================
  // ROLE BASED ACCESS
  // =========================
  if (allowedRoles && !allowedRoles.includes(user.role)) {
    return <Navigate to="/dashboard" replace />;
  }

  return children;
};

export default ProtectedRoute;
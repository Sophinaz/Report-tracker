import React from "react";
import { Navigate } from "react-router-dom";

export default function ProtectedRoute({ user, children, adminRequired = false }) {
  if (!user) return <Navigate to="/login" replace />;
  if (adminRequired && !user.is_admin) return <div className="card">Admin access required</div>;
  return children;
}

import React, { useEffect, useState } from "react";
import { Routes, Route, useNavigate, useLocation } from "react-router-dom";
import Nav from "./components/nav";
import Login from "./pages/Login";
import Register from "./pages/Register";
import AdminUsers from "./pages/AdminUsers";
import AdminRunReport from "./pages/AdminRunReport";
import UserReport from "./pages/UserReport";
import ProtectedRoute from "./components/ProtectedRoute";
import { getMe } from "./api";
import AdminDashboard from "./pages/AdminDashboard";

export default function App() {
  const [user, setUser] = useState(null);
  const navigate = useNavigate();
  const location = useLocation();
  
  // Don't show navbar on login and register pages
  const showNavbar = !['/login', '/register'].includes(location.pathname);

  // try load local session
  useEffect(() => {
    async function load() {
      try {
        const token = localStorage.getItem("access_token");
        if (!token) {
          setUser(null);
          return;
        }
        
        // Check if we're on login/register pages - don't try to load session
        if (['/login', '/register'].includes(location.pathname)) {
          setUser(null);
          return;
        }
        
        const me = await getMe();
        setUser(me);
      } catch (e) {
        console.log("Failed to load user session:", e);
        // Only clear token if it's a 401/403 error (unauthorized)
        if (e?.status === 401 || e?.status === 403) {
          localStorage.removeItem("access_token");
          // Only redirect to login if not already on auth pages
          if (!['/login', '/register'].includes(location.pathname)) {
            navigate("/login");
          }
        }
        setUser(null);
      }
    }
    load();
  }, [location.pathname]);

  const onLogin = (userObj) => {
    setUser(userObj);
    navigate("/");
  };

  const onLogout = () => {
    localStorage.removeItem("access_token");
    setUser(null);
    navigate("/login");
  };

  return (
    <div className="app">
      {showNavbar && <Nav user={user} onLogout={onLogout} />}
      <main className={showNavbar ? "container" : ""}>
      <Routes>
        <Route path="/login" element={<Login onLogin={onLogin} />} />
        <Route path="/register" element={<Register />} />

        <Route
          path="/admin/users"
          element={
            <ProtectedRoute user={user} adminRequired>
              <AdminUsers />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/run-report"
          element={
            <ProtectedRoute user={user} adminRequired>
              <AdminRunReport />
            </ProtectedRoute>
          }
        />

        {/* ✅ New */}
        <Route
          path="/admin"
          element={
            <ProtectedRoute user={user} adminRequired>
              <AdminDashboard />
            </ProtectedRoute>
          }
        />

        <Route
          path="/"
          element={
            <ProtectedRoute user={user}>
              <UserReport user={user} />
            </ProtectedRoute>
          }
        />

        <Route path="*" element={<div>Not Found</div>} />
      </Routes>

      </main>
    </div>
  );
}

import React from "react";
import { Link } from "react-router-dom";

export default function Nav({ user, onLogout }) {
  return (
    <nav className="top">
      <div>
        <span className="brand">Report Tracker</span>
        {user ? (
          <>
            <Link className="left-2" to="/">Dashboard</Link>
            {user.is_admin ? (
              <>
                <Link to="/admin">Admin</Link>
                <Link to="/admin/users">Users</Link>
                <Link to="/admin/run-report">Run Report</Link>
              </>
            ) : null}
          </>
        ) : null}
      </div>
      <div>
        {user ? (
          <>
            <span className="small">
              Signed in as <strong>{user.username}</strong>
            </span>
            <button onClick={onLogout} style={{ marginLeft: 12 }}>Logout</button>
          </>
        ) : (
          <>
            <Link to="/login">Login</Link>
            <Link to="/register">Register</Link>
          </>
        )}
      </div>
    </nav>
  );
}

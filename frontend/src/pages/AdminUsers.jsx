import React, { useEffect, useState } from "react";
import { getUsers, updateUser, createUser } from "../api";

export default function AdminUsers() {
  const [users, setUsers] = useState([]);
  const [err, setErr] = useState(null);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [newUser, setNewUser] = useState({ username: "", password: "", team_id: "", is_admin: false });

  async function load() {
    try {
      const res = await getUsers();
      setUsers(res);
    } catch (e) {
      setErr(e?.msg || JSON.stringify(e));
    }
  }

  useEffect(() => { load(); }, []);

  async function assignTeam(u, team_id) {
    try {
      await updateUser(u.id, { team_id });
      await load();
    } catch (e) {
      setErr(e?.msg || JSON.stringify(e));
    }
  }

  async function promote(u) {
    try {
      await updateUser(u.id, { is_admin: !u.is_admin });
      await load();
    } catch (e) {
      setErr(e?.msg || JSON.stringify(e));
    }
  }

  async function handleCreateUser() {
    try {
      setErr(null);
      if (!newUser.username || !newUser.password) {
        setErr("Username and password are required");
        return;
      }
      
      const userData = {
        username: newUser.username,
        password: newUser.password,
        team_id: newUser.team_id || null,
        is_admin: newUser.is_admin
      };
      
      await createUser(userData);
      setNewUser({ username: "", password: "", team_id: "", is_admin: false });
      setShowCreateForm(false);
      await load();
    } catch (e) {
      setErr(e?.msg || JSON.stringify(e));
    }
  }

  return (
    <div className="container">
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
          <h3>Users</h3>
          <button onClick={() => setShowCreateForm(!showCreateForm)}>
            {showCreateForm ? "Cancel" : "Create New User"}
          </button>
        </div>
        
        {showCreateForm && (
          <div style={{ marginBottom: 20, padding: 16, background: "#f8fafc", border: "1px solid #e5e7eb", borderRadius: 4 }}>
            <h4>Create New User</h4>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, marginBottom: 12 }}>
              <div>
                <label>Username:</label>
                <input
                  type="text"
                  value={newUser.username}
                  onChange={(e) => setNewUser({...newUser, username: e.target.value})}
                  placeholder="Enter username"
                />
              </div>
              <div>
                <label>Password:</label>
                <input
                  type="password"
                  value={newUser.password}
                  onChange={(e) => setNewUser({...newUser, password: e.target.value})}
                  placeholder="Enter password"
                />
              </div>
              <div>
                <label>Team ID:</label>
                <select
                  value={newUser.team_id}
                  onChange={(e) => setNewUser({...newUser, team_id: e.target.value})}
                >
                  <option value="">No Team</option>
                  <option value="1">1 - Flex Rate</option>
                  <option value="2">2 - Events</option>
                </select>
              </div>
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <input
                  type="checkbox"
                  id="is_admin"
                  checked={newUser.is_admin}
                  onChange={(e) => setNewUser({...newUser, is_admin: e.target.checked})}
                />
                <label htmlFor="is_admin">Admin User</label>
              </div>
            </div>
            <button onClick={handleCreateUser} style={{ background: "#10b981", color: "white" }}>
              Create User
            </button>
          </div>
        )}
        
        {err ? <div style={{color:"red", marginBottom: 12}}>{err}</div> : null}
        <table className="table">
          <thead><tr><th>ID</th><th>Username</th><th>Team</th><th>Admin</th><th>Actions</th></tr></thead>
          <tbody>
            {users.map(u => (
              <tr key={u.id}>
                <td>{u.id}</td>
                <td>{u.username}</td>
                <td>{u.team_id ?? "—"}</td>
                <td>{u.is_admin ? "Yes" : "No"}</td>
                <td>
                  <button onClick={() => assignTeam(u, 1)}>Assign Flex Rate (1)</button>{" "}
                  <button onClick={() => assignTeam(u, 2)}>Assign Events (2)</button>{" "}
                  <button onClick={() => promote(u)}>{u.is_admin ? "Demote" : "Promote"}</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

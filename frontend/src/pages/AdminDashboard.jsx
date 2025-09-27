import React, { useEffect, useState } from "react";
import { runReport, listReports, assignReport, getReportById } from "../api";

export default function AdminDashboard() {
  const [loadingRun, setLoadingRun] = useState(false);
  const [reports, setReports] = useState([]);
  const [err, setErr] = useState(null);
  const [selected, setSelected] = useState(null);

  async function refresh() {
    try {
      setErr(null);
      const rows = await listReports();
      setReports(rows);
      if (rows.length && !selected) {
        const full = await getReportById(rows[0].id);
        setSelected(full);
      }
      console.log(rows);
    } catch (e) {
      setErr(e?.msg || JSON.stringify(e));
    }
  }

  useEffect(() => { refresh(); }, []);

  async function onRun() {
    setLoadingRun(true);
    setErr(null);
    try {
      await runReport({});
      await refresh();
    } catch (e) {
      setErr(e?.msg || JSON.stringify(e));
    } finally {
      setLoadingRun(false);
    }
  }

  async function onPick(id) {
    try {
      const full = await getReportById(id);
      setSelected(full);
    } catch (e) {
      setErr(e?.msg || JSON.stringify(e));
    }
  }

  async function onAssign(team_id) {
    if (!selected) return;
    try {
      await assignReport(selected.id, team_id);
      await refresh();
    } catch (e) {
      setErr(e?.msg || JSON.stringify(e));
    }
  }

  return (
    <div className="container">
      <div className="card">
        <h3>Admin Dashboard</h3>
        <div className="small">Run & store the full report, assign it to a team, and download CSV/Excel.</div>
        {err ? <div style={{color:"red", marginTop:8}}>{err}</div> : null}

        <div style={{marginTop:12}}>
          <button onClick={onRun} disabled={loadingRun}>{loadingRun ? "Running..." : "Run & Store Report"}</button>
        </div>

        <div style={{display:"grid", gridTemplateColumns:"2fr 3fr", gap:16, marginTop:16}}>
          <div className="card">
            <h4>Stored Reports</h4>
            <table className="table">
              <thead><tr><th>ID</th><th>Team</th><th>Created</th><th>Actions</th></tr></thead>
              <tbody>
                {reports.map(r => (
                  <tr key={r.id}>
                    <td>{r.id}</td>
                    <td>{r.team_id ?? "—"}</td>
                    <td>{new Date(r.created_at).toLocaleString()}</td>
  
                  </tr>
                ))}
                {!reports.length && <tr><td colSpan={4}>No reports yet</td></tr>}
              </tbody>
            </table>
          </div>

          <div className="card">
            <h4>Selected Report</h4>
            {!selected ? (
              <div className="small">Pick a report on the left.</div>
            ) : (
              <>
                <div className="small">Report ID: {selected.id} • Assigned team: {selected.team_id ?? "—"} • Created: {new Date(selected.created_at).toLocaleString()}</div>
                <div style={{marginTop:8}}>
                  <button onClick={() => onAssign(1)}>Assign to Team 1 (Flex Rate)</button>{" "}
                  <button onClick={() => onAssign(2)}>Assign to Team 2 (Events)</button>
                </div>
                <pre style={{maxHeight:420, overflow:"auto", background:"#f8fafc", padding:12, marginTop:12}}>
                  {JSON.stringify(selected.report_json, null, 2)}
                </pre>
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

import React, { useEffect, useState } from "react";
import { getMyReport } from "../api";

function groupSummary(details) {
  const groups = {};
  details.forEach(d => {
    const g = d.GROUP || d.group || "Unknown";
    groups[g] = groups[g] || { sold: 0, left: 0, total: 0 };
    groups[g].sold += Number(d["spots SOLD"] ?? d.sold ?? 0);
    groups[g].left += Number(d["spots LEFT"] ?? d.left ?? 0);
    groups[g].total += Number(d["Total Spots"] ?? d.total ?? 0);
  });
  return groups;
}

export default function UserReport({ user }) {
  const [report, setReport] = useState(null);
  const [err, setErr] = useState(null);

  useEffect(() => {
    async function load() {
      try {
        const res = await getMyReport();
        setReport(res);
      } catch (e) {
        setErr(e?.msg || JSON.stringify(e));
      }
    }
    load();
  }, []);

  // if (err) return <div className="card">Error: {err}</div>;
  if (!report) return <div className="card">No report has been assigned to your team yet.</div>;
  

  const details = report.details || [];
  const groups = groupSummary(details);

  return (
    <div className="container">
      <div className="card">
        <h3>{report.venue} — {report.date}</h3>
        <div className="small">Event: {report.event_title ?? `${report.event_start} - ${report.event_end}`}</div>
        <div style={{ marginTop: 12 }}>
          <strong>Totals</strong>
          <div className="small">Inventory: {report.total_inventory} • Sold: {report.sold} • Left: {report.left}</div>
        </div>

        <div style={{ marginTop: 12 }}>
          <h4>Group summary</h4>
          <table className="table">
            <thead><tr><th>Group</th><th>Sold</th><th>Left</th><th>Total</th></tr></thead>
            <tbody>
              {Object.entries(groups).map(([k,v]) => (
                <tr key={k}><td>{k}</td><td>{v.sold}</td><td>{v.left}</td><td>{v.total}</td></tr>
              ))}
            </tbody>
          </table>
        </div>

        <div style={{ marginTop: 12 }}>
          <h4>Details</h4>
          <table className="table">
            <thead><tr><th>Group</th><th>Spot</th><th>Total</th><th>Sold</th><th>Left</th></tr></thead>
            <tbody>
              {details.map((d, idx) => (
                <tr key={idx}>
                  <td>{d.GROUP}</td>
                  <td>{d.SPOT}</td>
                  <td>{d["Total Spots"]}</td>
                  <td>{d["spots SOLD"]}</td>
                  <td>{d["spots LEFT"]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

      </div>
    </div>
  );
}

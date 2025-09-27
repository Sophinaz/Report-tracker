import React, { useState } from "react";
import { runReport } from "../api";

export default function AdminRunReport() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [err, setErr] = useState(null);
  const [progress, setProgress] = useState("");

  async function onRun() {
    setErr(null);
    setResult(null);
    setLoading(true);
    setProgress("Starting report generation...");
    
    try {
      // optional: pass sheet_path and token_path if backend supports it
      setProgress("Fetching data from SpotHero API...");
      const res = await runReport({});
      setResult(res.preview);
      setProgress("Report generated successfully!");
    } catch (e) {
      setErr(e?.msg || JSON.stringify(e));
      setProgress("");
    } finally {
      setLoading(false);
      // Clear progress message after a delay
      setTimeout(() => setProgress(""), 3000);
    }
  }

  return (
    <div className="container">
      <div className="card">
        <h3>Run Admin Report</h3>
        <div className="small">
          This triggers the backend report generator which fetches data from SpotHero API and processes Excel data. 
          <strong> This process can take 2-5 minutes to complete.</strong>
        </div>
        <div style={{ marginTop: 12 }}>
          <button onClick={onRun} disabled={loading}>
            {loading ? "Generating Report..." : "Run Report"}
          </button>
        </div>

        {loading && (
          <div style={{ marginTop: 12, padding: 12, background: "#f0f9ff", border: "1px solid #0ea5e9", borderRadius: 4 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <div className="spinner" style={{ width: 16, height: 16, border: "2px solid #e5e7eb", borderTop: "2px solid #0ea5e9", borderRadius: "50%", animation: "spin 1s linear infinite" }}></div>
              <span>{progress || "Processing..."}</span>
            </div>
            <div className="small" style={{ marginTop: 4, color: "#6b7280" }}>
              Please wait while we fetch real-time data and generate your report...
            </div>
          </div>
        )}

        {err ? (
          <div style={{color:"red", marginTop:12, padding: 12, background: "#fef2f2", border: "1px solid #fca5a5", borderRadius: 4}}>
            <strong>Error:</strong> {err}
          </div>
        ) : null}

        {result ? (
          <div style={{ marginTop: 12 }}>
            <h4>Report Generated Successfully!</h4>
            <div className="small" style={{ marginBottom: 8 }}>
              Venue: {result.venue} | Date: {result.date} | Sold: {result.sold ?? "—"} | Revenue: ${result.revenue?.toFixed(2) ?? "—"}
            </div>
            <pre style={{ maxHeight: 420, overflow: "auto", background: "#f8fafc", padding: 12, border: "1px solid #e5e7eb", borderRadius: 4 }}>
              {JSON.stringify(result, null, 2)}
            </pre>
          </div>
        ) : null}
      </div>
      
      <style jsx>{`
        @keyframes spin {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
}

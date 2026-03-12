import React, { useState } from "react";
import { uploadReport } from "../services/api";

export function UploadReport({ onUploadSuccess }) {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

  const handleFileChange = (e) => {
    setFile(e.target.files?.[0] ?? null);
    setError(null);
    setResult(null);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) {
      setError("Please select a CSV file.");
      return;
    }
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const data = await uploadReport(file);
      setResult(data);
      onUploadSuccess?.(data);
    } catch (err) {
      let message = "Upload failed";
      if (err.code === "ECONNABORTED" || err.message?.includes("timeout")) {
        message =
          "Request timed out. Check that the backend is running and DATABASE_URL points to Postgres (use port 5433 if Docker is on 5433).";
      } else if (err.response?.status === 500) {
        const d = err.response?.data?.detail;
        if (d != null && d !== "") {
          message = typeof d === "string" ? d : JSON.stringify(d);
        } else {
          message =
            "Server error (500). Check backend terminal for the traceback. Ensure Postgres is running and DATABASE_URL is correct.";
        }
      } else if (err.response?.data?.detail) {
        const d = err.response.data.detail;
        message = typeof d === "string" ? d : JSON.stringify(d);
      } else if (err.message) {
        message = err.message;
      }
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="upload-report" style={{ marginBottom: "1.5rem" }}>
      <h2>Upload Sales Report</h2>
      <form onSubmit={handleSubmit} style={{ display: "flex", gap: "0.5rem", alignItems: "center", flexWrap: "wrap" }}>
        <input
          type="file"
          accept=".csv"
          onChange={handleFileChange}
          disabled={loading}
        />
        <button type="submit" disabled={loading || !file}>
          {loading ? "Uploading…" : "Upload"}
        </button>
      </form>
      {error && <p className="error" style={{ color: "#c00", marginTop: "0.5rem" }}>{error}</p>}
      {result && (
        <div className="upload-result" style={{ marginTop: "1rem", padding: "0.75rem", background: "#f5f5f5", borderRadius: "4px" }}>
          <p><strong>Report ID:</strong> {result.report_id}</p>
          {(result.total_orders != null || result.total_taxable_revenue != null) && (
            <p><strong>Totals:</strong> Orders: {result.total_orders ?? "—"}, Taxable revenue: ${Number(result.total_taxable_revenue ?? 0).toLocaleString("en-US", { minimumFractionDigits: 2 })}, Shipping: ${Number(result.total_shipping ?? 0).toLocaleString("en-US", { minimumFractionDigits: 2 })}, Discounts: ${Number(result.total_discounts ?? 0).toLocaleString("en-US", { minimumFractionDigits: 2 })}</p>
          )}
          <p><strong>State revenue:</strong></p>
          <pre style={{ margin: "0.25rem 0", fontSize: "0.9rem" }}>
            {JSON.stringify(result.state_revenue, null, 2)}
          </pre>
          <p><strong>Workflows created:</strong></p>
          <pre style={{ margin: "0.25rem 0", fontSize: "0.9rem" }}>
            {JSON.stringify(result.workflows_created, null, 2)}
          </pre>
        </div>
      )}
    </section>
  );
}

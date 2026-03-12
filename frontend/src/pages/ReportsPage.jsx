import React, { useState } from "react";
import { uploadReport } from "../services/api";
import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/Card";

export function ReportsPage() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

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
    } catch (err) {
      setError(err.response?.data?.detail ?? err.message ?? "Upload failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Reports</h1>
      <Card>
        <CardHeader>
          <CardTitle>Upload Sales Report</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="flex flex-wrap items-center gap-3">
            <input
              type="file"
              accept=".csv"
              onChange={(e) => {
                setFile(e.target.files?.[0] ?? null);
                setError(null);
                setResult(null);
              }}
              disabled={loading}
              className="rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 px-3 py-2 text-sm"
            />
            <button
              type="submit"
              disabled={loading || !file}
              className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-50"
            >
              {loading ? "Uploading…" : "Upload"}
            </button>
          </form>
          {error && <p className="mt-2 text-sm text-red-600 dark:text-red-400">{error}</p>}
          {result && (
            <div className="mt-4 rounded-lg bg-gray-50 dark:bg-gray-800/50 p-4 space-y-2">
              <p><strong>Report ID:</strong> {result.report_id}</p>
              {result.total_orders != null && <p><strong>Total orders:</strong> {result.total_orders}</p>}
              {result.total_taxable_revenue != null && <p><strong>Total taxable revenue:</strong> ${Number(result.total_taxable_revenue).toLocaleString("en-US", { minimumFractionDigits: 2 })}</p>}
              <p><strong>Workflows created:</strong> {result.workflows_created?.length ?? 0}</p>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

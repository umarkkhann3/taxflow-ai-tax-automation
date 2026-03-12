import React, { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { getWorkflows } from "../services/api";
import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/Card";
import { Badge } from "../components/ui/Badge";
import { Skeleton } from "../components/ui/Skeleton";

const STATUS_VARIANT = {
  COMPLETED: "success",
  PENDING: "default",
  PROCESSING: "processing",
  RETRYING: "warning",
  FAILED: "error",
};

function formatDate(iso) {
  if (!iso) return "—";
  try {
    return new Date(iso).toLocaleString();
  } catch {
    return iso;
  }
}

export function WorkflowsPage() {
  const [workflows, setWorkflows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();

  const filterState = searchParams.get("state") || "";
  const filterStatus = searchParams.get("status") || "";
  const filterDate = searchParams.get("date") || "";

  useEffect(() => {
    getWorkflows()
      .then((data) => setWorkflows(Array.isArray(data) ? data : []))
      .catch((err) => setError(err.message || "Failed to load"))
      .finally(() => setLoading(false));
  }, []);

  const filtered = workflows.filter((w) => {
    if (filterState && (w.state || "").toUpperCase() !== filterState.toUpperCase()) return false;
    if (filterStatus && (w.status || "") !== filterStatus) return false;
    if (filterDate && w.created_at) {
      const d = w.created_at.slice(0, 10);
      if (d !== filterDate) return false;
    }
    return true;
  });

  const states = [...new Set(workflows.map((w) => w.state).filter(Boolean))].sort();
  const statuses = [...new Set(workflows.map((w) => w.status).filter(Boolean))].sort();

  if (loading) {
    return (
      <div className="space-y-4">
        <h1 className="text-2xl font-bold">Workflows</h1>
        <Skeleton className="h-10 w-full max-w-md" />
        <Skeleton className="h-64 w-full" />
      </div>
    );
  }

  if (error) {
    return (
      <div>
        <h1 className="text-2xl font-bold">Workflows</h1>
        <p className="text-red-600 dark:text-red-400 mt-2">{error}</p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Workflows</h1>
      </div>

      <Card>
        <CardHeader className="flex flex-row flex-wrap items-center gap-3">
          <CardTitle className="!mb-0">Filters</CardTitle>
          <select
            value={filterState}
            onChange={(e) => {
              const p = new URLSearchParams(searchParams);
              if (e.target.value) p.set("state", e.target.value);
              else p.delete("state");
              setSearchParams(p);
            }}
            className="rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 px-3 py-1.5 text-sm"
          >
            <option value="">All states</option>
            {states.map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
          <select
            value={filterStatus}
            onChange={(e) => {
              const p = new URLSearchParams(searchParams);
              if (e.target.value) p.set("status", e.target.value);
              else p.delete("status");
              setSearchParams(p);
            }}
            className="rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 px-3 py-1.5 text-sm"
          >
            <option value="">All statuses</option>
            {statuses.map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
          <input
            type="date"
            value={filterDate}
            onChange={(e) => {
              const p = new URLSearchParams(searchParams);
              if (e.target.value) p.set("date", e.target.value);
              else p.delete("date");
              setSearchParams(p);
            }}
            className="rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 px-3 py-1.5 text-sm"
          />
        </CardHeader>
        <CardContent className="p-0 overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800/50">
                <th className="text-left py-3 px-4 text-sm font-medium text-gray-600 dark:text-gray-400">State</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-gray-600 dark:text-gray-400">Revenue</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-gray-600 dark:text-gray-400">Tax Due</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-gray-600 dark:text-gray-400">Portal</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-gray-600 dark:text-gray-400">Status</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-gray-600 dark:text-gray-400">Created At</th>
              </tr>
            </thead>
            <tbody>
              {filtered.length === 0 ? (
                <tr>
                  <td colSpan={6} className="py-8 text-center text-gray-500 dark:text-gray-400">
                    No workflows match the filters. Upload a report to create workflows.
                  </td>
                </tr>
              ) : (
                filtered.map((wf) => (
                  <tr
                    key={wf.id}
                    onClick={() => navigate(`/workflows/${wf.id}`)}
                    className="border-b border-gray-100 dark:border-gray-800 hover:bg-gray-50 dark:hover:bg-gray-800/50 cursor-pointer transition-colors"
                  >
                    <td className="py-3 px-4 font-medium">{wf.state}</td>
                    <td className="py-3 px-4">${Number(wf.taxable_revenue || 0).toLocaleString("en-US", { minimumFractionDigits: 2 })}</td>
                    <td className="py-3 px-4">${Number(wf.tax_due || 0).toLocaleString("en-US", { minimumFractionDigits: 2 })}</td>
                    <td className="py-3 px-4 text-gray-600 dark:text-gray-400">{wf.state ? `${wf.state} Portal` : "—"}</td>
                    <td className="py-3 px-4">
                      <Badge variant={STATUS_VARIANT[wf.status] || "default"}>{wf.status}</Badge>
                    </td>
                    <td className="py-3 px-4 text-sm text-gray-500 dark:text-gray-400">{formatDate(wf.created_at)}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </CardContent>
      </Card>
    </div>
  );
}

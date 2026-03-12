import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getWorkflows } from "../services/api";
import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/Card";
import { Skeleton } from "../components/ui/Skeleton";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  Legend,
} from "recharts";

export function Overview() {
  const [workflows, setWorkflows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    getWorkflows()
      .then((data) => setWorkflows(Array.isArray(data) ? data : []))
      .catch((err) => setError(err.message || "Failed to load"))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="space-y-6">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Overview</h1>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <Card key={i}>
              <CardContent className="pt-5">
                <Skeleton className="h-4 w-24 mb-2" />
                <Skeleton className="h-8 w-20" />
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div>
        <h1 className="text-2xl font-bold">Overview</h1>
        <p className="text-red-600 dark:text-red-400 mt-2">{error}</p>
      </div>
    );
  }

  const totalRevenue = workflows.reduce((s, w) => s + (Number(w.taxable_revenue) || 0), 0);
  const totalTaxDue = workflows.reduce((s, w) => s + (Number(w.tax_due) || 0), 0);
  const activeCount = workflows.filter(
    (w) => w.status === "PENDING" || w.status === "PROCESSING" || w.status === "RETRYING"
  ).length;
  const failedCount = workflows.filter((w) => w.status === "FAILED").length;

  const byState = workflows.reduce((acc, w) => {
    const state = w.state || "Other";
    if (!acc[state]) acc[state] = { state, revenue: 0, taxDue: 0 };
    acc[state].revenue += Number(w.taxable_revenue) || 0;
    acc[state].taxDue += Number(w.tax_due) || 0;
    return acc;
  }, {});
  const revenueByState = Object.values(byState).sort((a, b) => b.revenue - a.revenue);

  const statusCounts = workflows.reduce((acc, w) => {
    const s = w.status || "UNKNOWN";
    acc[s] = (acc[s] || 0) + 1;
    return acc;
  }, {});
  const statusPie = Object.entries(statusCounts).map(([name, value]) => ({ name, value }));
  const COLORS = ["#10b981", "#f59e0b", "#ef4444", "#6b7280", "#3b82f6"];

  const taxCollectedData = revenueByState.slice(0, 8).map((d) => ({ name: d.state, tax: d.taxDue }));

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Overview</h1>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card className="hover:shadow-lg transition-shadow">
          <CardContent className="pt-5">
            <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Total Revenue</p>
            <p className="text-2xl font-bold text-gray-900 dark:text-white mt-1">
              ${totalRevenue.toLocaleString("en-US", { minimumFractionDigits: 2 })}
            </p>
          </CardContent>
        </Card>
        <Card className="hover:shadow-lg transition-shadow">
          <CardContent className="pt-5">
            <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Total Tax Due</p>
            <p className="text-2xl font-bold text-gray-900 dark:text-white mt-1">
              ${totalTaxDue.toLocaleString("en-US", { minimumFractionDigits: 2 })}
            </p>
          </CardContent>
        </Card>
        <Card className="hover:shadow-lg transition-shadow">
          <CardContent className="pt-5">
            <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Active Workflows</p>
            <p className="text-2xl font-bold text-indigo-600 dark:text-indigo-400 mt-1">{activeCount}</p>
            <Link to="/workflows?status=PENDING" className="text-xs text-indigo-600 dark:text-indigo-400 hover:underline mt-1 block">
              View workflows
            </Link>
          </CardContent>
        </Card>
        <Card className="hover:shadow-lg transition-shadow">
          <CardContent className="pt-5">
            <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Failed Workflows</p>
            <p className="text-2xl font-bold text-red-600 dark:text-red-400 mt-1">{failedCount}</p>
            <Link to="/workflows?status=FAILED" className="text-xs text-red-600 dark:text-red-400 hover:underline mt-1 block">
              View failed
            </Link>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Revenue by State</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={revenueByState.slice(0, 8)} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
                  <XAxis dataKey="state" tick={{ fontSize: 12 }} />
                  <YAxis tick={{ fontSize: 12 }} tickFormatter={(v) => "$" + v} />
                  <Tooltip formatter={(v) => ["$" + Number(v).toLocaleString(), "Revenue"]} />
                  <Bar dataKey="revenue" fill="#6366f1" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Tax Collected</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={taxCollectedData} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
                  <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                  <YAxis tick={{ fontSize: 12 }} tickFormatter={(v) => "$" + v} />
                  <Tooltip formatter={(v) => ["$" + Number(v).toLocaleString(), "Tax"]} />
                  <Line type="monotone" dataKey="tax" stroke="#10b981" strokeWidth={2} dot={{ r: 4 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Workflow Status Distribution</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={statusPie}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={90}
                  paddingAngle={2}
                  dataKey="value"
                  nameKey="name"
                  label={({ name, percent }) => name + " " + (percent * 100).toFixed(0) + "%"}
                >
                  {statusPie.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Legend />
                <Tooltip formatter={(v, name) => [v, name]} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

import React, { useEffect, useState } from "react";
import { getWorkflows } from "../services/api";

export function WorkflowTable({ onSelectWorkflow, refreshTrigger }) {
  const [workflows, setWorkflows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getWorkflows();
      setWorkflows(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(err.response?.data?.detail ?? err.message ?? "Failed to load workflows");
      setWorkflows([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [refreshTrigger]);

  if (loading) return <p>Loading workflows…</p>;
  if (error) return <p style={{ color: "#c00" }}>{error}</p>;

  return (
    <section className="workflow-table">
      <h2>Workflows</h2>
      {workflows.length === 0 ? (
        <p>No workflows yet. Upload a report to create workflows.</p>
      ) : (
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr style={{ borderBottom: "1px solid #ccc" }}>
              <th style={{ textAlign: "left", padding: "0.5rem" }}>State</th>
              <th style={{ textAlign: "left", padding: "0.5rem" }}>Tax due</th>
              <th style={{ textAlign: "left", padding: "0.5rem" }}>Status</th>
            </tr>
          </thead>
          <tbody>
            {workflows.map((wf) => (
              <tr
                key={wf.id}
                onClick={() => onSelectWorkflow?.(wf.id)}
                style={{
                  borderBottom: "1px solid #eee",
                  cursor: onSelectWorkflow ? "pointer" : "default",
                }}
              >
                <td style={{ padding: "0.5rem" }}>{wf.state}</td>
                <td style={{ padding: "0.5rem" }}>{wf.tax_due}</td>
                <td style={{ padding: "0.5rem" }}>{wf.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}

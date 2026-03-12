import React, { useEffect, useState } from "react";
import { getWorkflow, getAISummary } from "../services/api";
import { LogViewer } from "../components/LogViewer";

export function WorkflowDetails({ workflowId, onBack }) {
  const [workflow, setWorkflow] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [summary, setSummary] = useState(null);
  const [summaryLoading, setSummaryLoading] = useState(false);
  const [summaryError, setSummaryError] = useState(null);

  useEffect(() => {
    if (!workflowId) return;
    let cancelled = false;
    setLoading(true);
    setError(null);
    getWorkflow(workflowId)
      .then((data) => {
        if (!cancelled) setWorkflow(data);
      })
      .catch((err) => {
        if (!cancelled) setError(err.response?.data?.detail ?? err.message ?? "Failed to load workflow");
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => { cancelled = true; };
  }, [workflowId]);

  const handleGenerateSummary = async () => {
    if (!workflow?.logs?.length) {
      setSummaryError("No logs to summarize.");
      return;
    }
    const logMessages = workflow.logs.map((l) => l.message);
    setSummaryLoading(true);
    setSummaryError(null);
    setSummary(null);
    try {
      const data = await getAISummary(logMessages);
      setSummary(data.summary ?? "");
    } catch (err) {
      setSummaryError(err.response?.data?.detail ?? err.message ?? "Failed to get summary");
    } finally {
      setSummaryLoading(false);
    }
  };

  if (loading) return <p>Loading workflow…</p>;
  if (error) return <p style={{ color: "#c00" }}>{error}</p>;
  if (!workflow) return null;

  return (
    <div className="workflow-details">
      <button type="button" onClick={onBack} style={{ marginBottom: "1rem" }}>
        ← Back to dashboard
      </button>
      <h2>Workflow #{workflow.id}</h2>
      <p><strong>State:</strong> {workflow.state} · <strong>Tax due:</strong> {workflow.tax_due} · <strong>Status:</strong> {workflow.status}</p>

      <section style={{ marginTop: "1.5rem" }}>
        <h3>Steps</h3>
        {workflow.steps?.length ? (
          <ul style={{ listStyle: "none", padding: 0 }}>
            {workflow.steps.map((s) => (
              <li key={s.id} style={{ padding: "0.5rem 0", borderBottom: "1px solid #eee" }}>
                <strong>{s.step_name}</strong> — {s.status}
                {s.error && <span style={{ color: "#c00" }}> — {s.error}</span>}
              </li>
            ))}
          </ul>
        ) : (
          <p>No steps recorded.</p>
        )}
      </section>

      <section style={{ marginTop: "1.5rem" }}>
        <h3>Logs</h3>
        <LogViewer logs={workflow.logs} />
      </section>

      <section style={{ marginTop: "1.5rem" }}>
        <button
          type="button"
          onClick={handleGenerateSummary}
          disabled={summaryLoading || !workflow.logs?.length}
        >
          {summaryLoading ? "Generating…" : "Generate AI Summary"}
        </button>
        {summaryError && <p style={{ color: "#c00", marginTop: "0.5rem" }}>{summaryError}</p>}
        {summary && (
          <div style={{ marginTop: "0.75rem", padding: "0.75rem", background: "#f0f8ff", borderRadius: "4px" }}>
            <strong>AI Summary</strong>
            <p style={{ margin: "0.5rem 0 0", whiteSpace: "pre-wrap" }}>{summary}</p>
          </div>
        )}
      </section>
    </div>
  );
}

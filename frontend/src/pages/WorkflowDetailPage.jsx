import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { getWorkflow, getAISummary } from "../services/api";
import { LogViewer } from "../components/LogViewer";
import { WorkflowFlow } from "../components/WorkflowFlow";
import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/Card";
import { Badge } from "../components/ui/Badge";
import { Skeleton } from "../components/ui/Skeleton";

const STATUS_VARIANT = { COMPLETED: "success", PENDING: "default", PROCESSING: "processing", FAILED: "error", RETRYING: "warning" };

export function WorkflowDetailPage() {
  const { workflowId } = useParams();
  const navigate = useNavigate();
  const [workflow, setWorkflow] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [summary, setSummary] = useState(null);
  const [summaryLoading, setSummaryLoading] = useState(false);
  const [summaryError, setSummaryError] = useState(null);
  const [selectedStepLogs, setSelectedStepLogs] = useState(null);

  useEffect(() => {
    if (!workflowId) return;
    let cancelled = false;
    setLoading(true);
    setError(null);
    getWorkflow(Number(workflowId))
      .then((data) => { if (!cancelled) setWorkflow(data); })
      .catch((err) => { if (!cancelled) setError(err.response?.data?.detail ?? err.message ?? "Failed to load"); })
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, [workflowId]);

  const handleGenerateSummary = async () => {
    if (!workflow?.logs?.length) {
      setSummaryError("No logs to summarize.");
      return;
    }
    setSummaryLoading(true);
    setSummaryError(null);
    setSummary(null);
    try {
      const data = await getAISummary(workflow.logs.map((l) => l.message));
      setSummary(data.summary ?? "");
    } catch (err) {
      setSummaryError(err.response?.data?.detail ?? err.message ?? "Failed to get summary");
    } finally {
      setSummaryLoading(false);
    }
  };

  const handleNodeClick = (nodeId, step) => {
    if (!step || !workflow?.logs) {
      setSelectedStepLogs(null);
      return;
    }
    const stepName = (step.step_name || "").toLowerCase();
    const relevant = workflow.logs.filter((log) =>
      (log.message || "").toLowerCase().includes(stepName.replace(/_/g, " "))
    );
    setSelectedStepLogs({ step, logs: relevant.length ? relevant : workflow.logs });
  };

  if (loading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-8 w-48" />
        <Skeleton className="h-64 w-full" />
      </div>
    );
  }
  if (error || !workflow) {
    return (
      <div>
        <button type="button" onClick={() => navigate("/workflows")} className="text-indigo-600 dark:text-indigo-400 hover:underline mb-2">
          ← Back to Workflows
        </button>
        <p className="text-red-600 dark:text-red-400">{error || "Not found"}</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center gap-3">
        <button
          type="button"
          onClick={() => navigate("/workflows")}
          className="rounded-lg border border-gray-300 dark:border-gray-600 px-3 py-1.5 text-sm hover:bg-gray-50 dark:hover:bg-gray-800"
        >
          ← Back to Workflows
        </button>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Workflow #{workflow.id}</h1>
        <Badge variant={STATUS_VARIANT[workflow.status] || "default"}>{workflow.status}</Badge>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <Card>
          <CardContent className="pt-5">
            <p className="text-sm text-gray-500 dark:text-gray-400">State</p>
            <p className="font-semibold">{workflow.state}</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-5">
            <p className="text-sm text-gray-500 dark:text-gray-400">Tax Due</p>
            <p className="font-semibold">${Number(workflow.tax_due || 0).toLocaleString("en-US", { minimumFractionDigits: 2 })}</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-5">
            <p className="text-sm text-gray-500 dark:text-gray-400">Taxable Revenue</p>
            <p className="font-semibold">${Number(workflow.taxable_revenue || 0).toLocaleString("en-US", { minimumFractionDigits: 2 })}</p>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Workflow Steps</CardTitle>
        </CardHeader>
        <CardContent>
          <WorkflowFlow steps={workflow.steps || []} onNodeClick={handleNodeClick} />
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">Click a node to view logs for that step.</p>
        </CardContent>
      </Card>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>{selectedStepLogs ? `Logs: ${selectedStepLogs.step?.step_name || "Step"}` : "Logs"}</CardTitle>
          </CardHeader>
          <CardContent>
            <LogViewer logs={selectedStepLogs?.logs ?? workflow.logs ?? []} />
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle>AI Summary</CardTitle>
            <button
              type="button"
              onClick={handleGenerateSummary}
              disabled={summaryLoading || !workflow.logs?.length}
              className="rounded-lg bg-indigo-600 px-3 py-1.5 text-sm text-white hover:bg-indigo-700 disabled:opacity-50"
            >
              {summaryLoading ? "Generating…" : "Generate"}
            </button>
          </CardHeader>
          <CardContent>
            {summaryError && <p className="text-sm text-red-600 dark:text-red-400">{summaryError}</p>}
            {summary && (
              <div className="rounded-lg bg-gray-50 dark:bg-gray-800/50 p-4">
                <p className="text-sm whitespace-pre-wrap text-gray-700 dark:text-gray-300">{summary}</p>
              </div>
            )}
            {!summary && !summaryError && (
              <p className="text-sm text-gray-500 dark:text-gray-400">Click Generate to summarize workflow logs with AI.</p>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

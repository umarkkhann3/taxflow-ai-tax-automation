/**
 * API client for TaxFlow backend.
 * Base URL: http://localhost:8000
 */

import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8000",
  headers: { "Content-Type": "application/json" },
});

const API_BASE = "http://localhost:8000";

/**
 * Upload a sales report CSV.
 * POST /reports/upload
 * Uses direct axios.post so no Content-Type is set (browser sets multipart/form-data with boundary).
 * @param {File} file - CSV file
 * @returns {Promise<{ report_id, state_revenue, workflows_created }>}
 */
export async function uploadReport(file) {
  const formData = new FormData();
  formData.append("file", file);
  const { data } = await axios.post(`${API_BASE}/reports/upload`, formData, {
    timeout: 25000,
    headers: {},
  });
  return data;
}

/**
 * Fetch all workflows.
 * GET /workflows
 * @returns {Promise<Array<{ id, report_id, state, tax_due, status, created_at }>>}
 */
export async function getWorkflows() {
  const { data } = await api.get("/workflows");
  return data;
}

/**
 * Fetch a single workflow with steps and logs.
 * GET /workflows/:id
 * @param {number} workflowId
 * @returns {Promise<{ id, report_id, state, tax_due, status, steps, logs }>}
 */
export async function getWorkflow(workflowId) {
  const { data } = await api.get(`/workflows/${workflowId}`);
  return data;
}

/**
 * Get workflow logs (from getWorkflow response).
 * Helper that fetches workflow and returns logs.
 * @param {number} workflowId
 * @returns {Promise<Array<{ id, message, timestamp }>>}
 */
export async function getWorkflowLogs(workflowId) {
  const workflow = await getWorkflow(workflowId);
  return workflow.logs || [];
}

/**
 * Get AI summary for a list of log messages.
 * POST /ai/summarize-logs
 * @param {string[]} logs - Array of log message strings
 * @returns {Promise<{ summary: string }>}
 */
export async function getAISummary(logs) {
  const { data } = await api.post("/ai/summarize-logs", { logs });
  return data;
}

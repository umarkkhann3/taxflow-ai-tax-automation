import React from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { Layout } from "../components/Layout";
import { Overview } from "./Overview";
import { WorkflowsPage } from "./WorkflowsPage";
import { WorkflowDetailPage } from "./WorkflowDetailPage";
import { ReportsPage } from "./ReportsPage";
import { TaxRulesPage } from "./TaxRulesPage";
import { AutomationLogsPage } from "./AutomationLogsPage";

export const App: React.FC = () => {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Overview />} />
          <Route path="workflows" element={<WorkflowsPage />} />
          <Route path="workflows/:workflowId" element={<WorkflowDetailPage />} />
          <Route path="reports" element={<ReportsPage />} />
          <Route path="tax-rules" element={<TaxRulesPage />} />
          <Route path="automation-logs" element={<AutomationLogsPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
};

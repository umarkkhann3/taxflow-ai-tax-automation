import React, { useState } from "react";
import { UploadReport } from "./UploadReport";
import { WorkflowTable } from "../components/WorkflowTable";
import { WorkflowDetails } from "./WorkflowDetails";

export function Dashboard() {
  const [selectedWorkflowId, setSelectedWorkflowId] = useState(null);
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  const handleUploadSuccess = () => {
    setRefreshTrigger((t) => t + 1);
  };

  if (selectedWorkflowId != null) {
    return (
      <WorkflowDetails
        workflowId={selectedWorkflowId}
        onBack={() => setSelectedWorkflowId(null)}
      />
    );
  }

  return (
    <div className="dashboard" style={{ padding: "1.5rem", fontFamily: "system-ui, sans-serif" }}>
      <h1>TaxFlow Operations Dashboard</h1>
      <UploadReport onUploadSuccess={handleUploadSuccess} />
      <WorkflowTable
        onSelectWorkflow={setSelectedWorkflowId}
        refreshTrigger={refreshTrigger}
      />
    </div>
  );
}

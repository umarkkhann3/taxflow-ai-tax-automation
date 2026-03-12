import React from "react";
import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/Card";

export function AutomationLogsPage() {
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Automation Logs</h1>
      <Card>
        <CardHeader>
          <CardTitle>Automation Logs</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-gray-600 dark:text-gray-400">
            View workflow step logs and execution history in the Workflow detail page. Select a workflow and use the Logs panel or click a step in the flow diagram.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}

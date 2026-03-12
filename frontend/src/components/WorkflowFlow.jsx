import React, { useCallback, useMemo } from "react";
import { ReactFlow, Background, Controls, MiniMap, useNodesState, useEdgesState } from "@xyflow/react";
import "@xyflow/react/dist/style.css";

const DISPLAY_NAMES = {
  load_report: "Load Report",
  aggregate_revenue: "Aggregate Revenue",
  fetch_tax_rule: "Fetch Tax Rule",
  evaluate_nexus: "Evaluate Nexus",
  calculate_tax: "Calculate Tax",
  submit_portal: "Submit Portal",
  validate_confirmation: "Validate Confirmation",
  mark_completed: "Mark Completed",
};

function stepNameToId(name) {
  return (name || "").toLowerCase().replace(/\s+/g, "_");
}

function statusToColor(status) {
  if (status === "COMPLETED") return "#10b981";
  if (status === "PROCESSING" || status === "RETRYING" || status === "PENDING") return "#f59e0b";
  if (status === "FAILED") return "#ef4444";
  return "#6b7280";
}

function displayLabel(stepName) {
  const key = stepNameToId(stepName);
  return DISPLAY_NAMES[key] || (stepName || "Step").replace(/_/g, " ");
}

export function WorkflowFlow({ steps = [], onNodeClick }) {
  const orderedSteps = useMemo(() => {
    const order = [
      "load_report",
      "aggregate_revenue",
      "fetch_tax_rule",
      "evaluate_nexus",
      "calculate_tax",
      "submit_portal",
      "validate_confirmation",
      "mark_completed",
    ];
    const byKey = steps.reduce((acc, s) => {
      acc[stepNameToId(s.step_name)] = s;
      return acc;
    }, {});
    const result = [];
    order.forEach((key) => {
      if (byKey[key]) result.push(byKey[key]);
    });
    steps.forEach((s) => {
      const id = stepNameToId(s.step_name);
      if (!order.includes(id)) result.push(s);
    });
    return result.length ? result : steps;
  }, [steps]);

  const initialNodes = useMemo(
    () =>
      orderedSteps.map((s, i) => {
        const id = "step_" + i + "_" + stepNameToId(s.step_name);
        const status = s.status || "PENDING";
        const fill = statusToColor(status);
        return {
          id,
          type: "default",
          position: { x: 60 + (i % 4) * 180, y: 60 + Math.floor(i / 4) * 100 },
          data: { label: displayLabel(s.step_name), stepIndex: i },
          style: {
            background: fill,
            color: "#fff",
            border: "none",
            borderRadius: 8,
            padding: "8px 12px",
            fontWeight: 600,
          },
        };
      }),
    [orderedSteps]
  );

  const initialEdges = useMemo(() => {
    const edges = [];
    for (let i = 0; i < initialNodes.length - 1; i++) {
      edges.push({
        id: "e-" + initialNodes[i].id + "-" + initialNodes[i + 1].id,
        source: initialNodes[i].id,
        target: initialNodes[i + 1].id,
      });
    }
    return edges;
  }, [initialNodes]);

  const [nodes, , onNodesChange] = useNodesState(initialNodes);
  const [edges, , onEdgesChange] = useEdgesState(initialEdges);

  const onNodeClickHandler = useCallback(
    (_, node) => {
      const idx = node.data?.stepIndex;
      const step = typeof idx === "number" && orderedSteps[idx] ? orderedSteps[idx] : null;
      onNodeClick?.(node.id, step);
    },
    [orderedSteps, onNodeClick]
  );

  return (
    <div className="h-[400px] w-full rounded-lg border border-gray-200 dark:border-gray-700">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onNodeClick={onNodeClickHandler}
        fitView
        attributionPosition="bottom-left"
      >
        <Background />
        <Controls />
        <MiniMap />
      </ReactFlow>
    </div>
  );
}

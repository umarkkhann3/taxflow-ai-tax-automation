import React from "react";

/**
 * Display a list of workflow log entries.
 * @param {{ logs: Array<{ id?: number, message: string, timestamp?: string }> }} props
 */
export function LogViewer({ logs }) {
  const list = Array.isArray(logs) ? logs : [];

  if (list.length === 0) {
    return <p>No logs.</p>;
  }

  return (
    <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
      {list.map((log, i) => (
        <li
          key={log.id ?? i}
          style={{
            padding: "0.35rem 0",
            borderBottom: "1px solid #eee",
            fontSize: "0.9rem",
          }}
        >
          {log.timestamp && (
            <span style={{ color: "#666", marginRight: "0.5rem" }}>
              [{String(log.timestamp).slice(0, 19)}]
            </span>
          )}
          {log.message}
        </li>
      ))}
    </ul>
  );
}

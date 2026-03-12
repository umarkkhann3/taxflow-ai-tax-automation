import React from "react";

const variants = {
  default: "bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200",
  success: "bg-emerald-100 dark:bg-emerald-900/40 text-emerald-800 dark:text-emerald-300",
  warning: "bg-amber-100 dark:bg-amber-900/40 text-amber-800 dark:text-amber-300",
  error: "bg-red-100 dark:bg-red-900/40 text-red-800 dark:text-red-300",
  processing: "bg-blue-100 dark:bg-blue-900/40 text-blue-800 dark:text-blue-300",
};

export function Badge({ children, variant = "default", className = "" }) {
  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${variants[variant] || variants.default} ${className}`}
    >
      {children}
    </span>
  );
}

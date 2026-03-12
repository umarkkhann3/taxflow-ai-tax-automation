import React from "react";
import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/Card";

export function TaxRulesPage() {
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Tax Rules</h1>
      <Card>
        <CardHeader>
          <CardTitle>Tax Rules</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-gray-600 dark:text-gray-400">
            Manage tax rules via the API: <code className="rounded bg-gray-100 dark:bg-gray-800 px-1">GET/POST /tax-rules</code>
          </p>
          <p className="text-sm text-gray-500 dark:text-gray-500 mt-2">
            Use the seed script <code className="rounded bg-gray-100 dark:bg-gray-800 px-1">python scripts/seed_tax_rules.py</code> to create default rules for CA, NY, TX, FL, WA.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}

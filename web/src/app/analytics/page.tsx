"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";

type Metric = { metric_date: string; one_rm_est?: number | null; total_volume: number };

export default function AnalyticsPage() {
  const [metrics, setMetrics] = useState<Metric[]>([]);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    const token = localStorage.getItem("token") || undefined;
    if (!token) { setErr("Sign in"); return; }
    api<Metric[]>(`/metrics/progress?exercise_id=1`, {}, token).then(setMetrics).catch(e=>setErr(e.message));
  }, []);

  return (
    <main className="p-6 max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold">Analytics</h1>
      {err && <p className="text-red-600 text-sm">{err}</p>}
      <ul className="mt-4 space-y-2">
        {metrics.map((m, idx) => (
          <li key={idx} className="border rounded p-3 text-sm">
            <div>{m.metric_date}</div>
            <div>e1RM: {m.one_rm_est?.toFixed?.(1) ?? "-"}</div>
            <div>Volume: {m.total_volume.toFixed(1)}</div>
          </li>
        ))}
      </ul>
    </main>
  );
}
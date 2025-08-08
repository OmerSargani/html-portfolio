"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";

type Session = { id: number; started_at: string; completed_at?: string | null };

export default function HistoryPage() {
  const [sessions, setSessions] = useState<Session[]>([]);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    const token = localStorage.getItem("token") || undefined;
    if (!token) { setErr("Sign in"); return; }
    api<Session[]>("/sessions/", {}, token).then(setSessions).catch(e=>setErr(e.message));
  }, []);

  return (
    <main className="p-6 max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold">History</h1>
      {err && <p className="text-red-600 text-sm">{err}</p>}
      <ul className="mt-4 space-y-2">
        {sessions.map(s => (
          <li key={s.id} className="border rounded p-3">
            <div className="text-sm">Session #{s.id}</div>
            <div className="text-xs text-gray-500">Started: {s.started_at}</div>
            {s.completed_at && <div className="text-xs text-gray-500">Completed: {s.completed_at}</div>}
          </li>
        ))}
      </ul>
    </main>
  );
}
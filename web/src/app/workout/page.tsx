"use client";

import { useState } from "react";
import { api } from "@/lib/api";

export default function WorkoutPage() {
  const [sessionId, setSessionId] = useState<number | null>(null);
  const [exerciseId, setExerciseId] = useState<number>(1);
  const [reps, setReps] = useState<number>(5);
  const [weight, setWeight] = useState<number>(100);
  const [msg, setMsg] = useState<string | null>(null);

  async function start() {
    const token = localStorage.getItem("token") || undefined;
    if (!token) { setMsg("Please sign in first"); return; }
    const res = await api<{ id: number }>("/sessions/", { method: "POST", body: JSON.stringify({}) }, token);
    setSessionId(res.id);
    setMsg(`Session ${res.id} started`);
  }

  async function logSet() {
    const token = localStorage.getItem("token") || undefined;
    if (!token || !sessionId) { setMsg("Start a session first"); return; }
    await api(`/sessions/${sessionId}`, { method: "PATCH", body: JSON.stringify({
      sets: [{ exercise_id: exerciseId, order_index: 0, actual: { reps, weight } }]
    }) }, token);
    setMsg("Set logged");
  }

  return (
    <main className="p-6 max-w-md mx-auto">
      <h1 className="text-2xl font-bold">Workout</h1>
      <div className="mt-4 grid gap-2">
        <button onClick={start} className="px-4 py-2 rounded bg-blue-600 text-white w-fit">Start Session</button>
        <div className="grid gap-2">
          <input className="border px-3 py-2 rounded" type="number" value={exerciseId} onChange={(e)=>setExerciseId(Number(e.target.value))} />
          <input className="border px-3 py-2 rounded" type="number" value={reps} onChange={(e)=>setReps(Number(e.target.value))} />
          <input className="border px-3 py-2 rounded" type="number" value={weight} onChange={(e)=>setWeight(Number(e.target.value))} />
          <button onClick={logSet} className="px-4 py-2 rounded bg-gray-800 text-white w-fit">Log Set</button>
        </div>
        {msg && <p className="text-green-700 text-sm">{msg}</p>}
      </div>
    </main>
  );
}
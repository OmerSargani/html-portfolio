"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";

type Exercise = { id: number; name: string };

type TemplateExerciseIn = {
  exercise_id: number;
  order_index: number;
};

export default function ProgramsPage() {
  const [exercises, setExercises] = useState<Exercise[]>([]);
  const [name, setName] = useState("");
  const [selected, setSelected] = useState<number | null>(null);
  const [msg, setMsg] = useState<string | null>(null);

  useEffect(() => {
    api<Exercise[]>("/exercises/").then(setExercises);
  }, []);

  async function createTemplate() {
    setMsg(null);
    const token = localStorage.getItem("token") || undefined;
    if (!token) { setMsg("Please sign in first"); return; }
    const payload = {
      name,
      exercises: selected ? [{ exercise_id: selected, order_index: 0 } as TemplateExerciseIn] : [],
    };
    const res = await api("/templates/", { method: "POST", body: JSON.stringify(payload) }, token);
    setMsg(`Created template ${name}`);
  }

  return (
    <main className="p-6 max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold">Programs</h1>
      <div className="mt-4 grid gap-2">
        <input className="border px-3 py-2 rounded" placeholder="Template name" value={name} onChange={(e)=>setName(e.target.value)} />
        <select className="border px-3 py-2 rounded" value={selected ?? ""} onChange={(e)=>setSelected(Number(e.target.value) || null)}>
          <option value="">Select an exercise</option>
          {exercises.map(e => <option key={e.id} value={e.id}>{e.name}</option>)}
        </select>
        <button onClick={createTemplate} className="px-4 py-2 bg-blue-600 text-white rounded w-fit">Create Template</button>
        {msg && <p className="text-green-700 text-sm">{msg}</p>}
      </div>
    </main>
  );
}
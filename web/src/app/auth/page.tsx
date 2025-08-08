"use client";

import { useState } from "react";
import { api } from "@/lib/api";
import { useRouter } from "next/navigation";

export default function AuthPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();

  async function submit(path: "/auth/signup" | "/auth/login") {
    setError(null);
    try {
      const res = await api<{ access_token: string; user_id: number }>(path, {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      localStorage.setItem("token", res.access_token);
      router.push("/programs");
    } catch (e: any) {
      setError(e.message);
    }
  }

  return (
    <main className="p-6 max-w-md mx-auto">
      <h1 className="text-2xl font-bold mb-4">Sign in / Sign up</h1>
      <div className="grid gap-2">
        <input className="border px-3 py-2 rounded" placeholder="Email" value={email} onChange={(e)=>setEmail(e.target.value)} />
        <input className="border px-3 py-2 rounded" type="password" placeholder="Password" value={password} onChange={(e)=>setPassword(e.target.value)} />
        {error && <p className="text-red-600 text-sm">{error}</p>}
        <div className="flex gap-2 mt-2">
          <button className="px-4 py-2 bg-blue-600 text-white rounded" onClick={()=>submit("/auth/login")}>Log in</button>
          <button className="px-4 py-2 bg-gray-800 text-white rounded" onClick={()=>submit("/auth/signup")}>Sign up</button>
        </div>
      </div>
    </main>
  );
}
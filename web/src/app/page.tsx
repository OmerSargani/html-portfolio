"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";

export default function HomePage() {
  const [status, setStatus] = useState<string>("loading...");

  useEffect(() => {
    api<{ status: string }>("/").then((r) => setStatus(r.status)).catch((e) => setStatus("error"));
  }, []);

  return (
    <main className="p-6 max-w-3xl mx-auto">
      <h1 className="text-3xl font-bold">Workout Builder</h1>
      <p className="text-sm text-gray-500">API status: {status}</p>
      <div className="mt-6 grid gap-4">
        <Link href="/auth" className="px-4 py-2 rounded bg-blue-600 text-white w-fit">Sign in</Link>
        <Link href="/programs" className="underline">Programs</Link>
        <Link href="/workout" className="underline">Start Workout</Link>
        <Link href="/history" className="underline">History</Link>
        <Link href="/analytics" className="underline">Analytics</Link>
      </div>
    </main>
  );
}

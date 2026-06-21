"use client";
import { useState } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function Home() {
  const [query, setQuery] = useState("");
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  async function submit() {
    setLoading(true);
    const res = await fetch(`${API_URL}/agent?query=${encodeURIComponent(query)}`, {
      method: "POST",
    });
    setResult(await res.json());
    setLoading(false);
  }

  async function testSolver() {
    setLoading(true);
    const res = await fetch(`${API_URL}/solve?employees=50&days=7`, { method: "POST" });
    setResult(await res.json());
    setLoading(false);
  }

  return (
    <main className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-2">Workforce Scheduler</h1>
        <p className="text-gray-600 mb-8">AI-native scheduling for security & healthcare</p>

        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <h2 className="font-semibold mb-3">Test the Agent</h2>
          <div className="flex gap-2 mb-3">
            <input
              className="flex-1 border rounded px-3 py-2"
              placeholder="e.g., 'When is my next shift?' or 'I can't work Friday, find coverage'"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
            <button
              className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
              onClick={submit}
              disabled={loading}
            >
              {loading ? "..." : "Send"}
            </button>
          </div>
          <button
            className="text-sm text-gray-500 underline"
            onClick={testSolver}
            disabled={loading}
          >
            Or test solver directly (50 employees, 7 days)
          </button>
        </div>

        {result && (
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="font-semibold mb-3">Result</h2>
            <pre className="bg-gray-100 p-4 rounded text-sm overflow-auto">
              {JSON.stringify(result, null, 2)}
            </pre>
          </div>
        )}
      </div>
    </main>
  );
}

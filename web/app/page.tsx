"use client";

import { useState } from "react";
import ReactMarkdown from "react-markdown";

type Source = { id: number; title: string };

export default function Home() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState<Source[]>([]);
  const [loading, setLoading] = useState(false);

  async function handleAsk(e: React.FormEvent) {
    e.preventDefault();
    if (!question.trim()) return;
    setLoading(true);
    setAnswer("");
    setSources([]);
    const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/ask`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ question }) })
    const data = await res.json();
    setAnswer(data.answer);
    setSources(data.sources);

    setLoading(false);
  }
  const citedSources = sources.filter((s) => answer.includes(`[${s.id}]`));   

  return (
    <main className="mx-auto max-w-2xl p-8">
      <h1 className="mb-4 text-2xl font-bold">Brand Bible RAG</h1>
      <form onSubmit={handleAsk} className="flex gap-2">
        <input
          className="flex-1 rounded border bg-white p-2 text-black"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question about the brand bible..."
        />
        <button
          className="rounded bg-black px-4 py-2 text-white disabled:opacity-50"
          disabled={loading}
        >
          {loading ? "Thinking..." : "Ask"}
        </button>
      </form>
      {answer && (
        <>
        <div className="mt-6 rounded border p-4 space-y-3 [&_ul]:list-disc [&_ul]:pl-6 [&_ol]:list-decimal [&_ol]:pl-6">
          <ReactMarkdown>{answer}</ReactMarkdown>
        </div>
        <h3 className="mt-4 text-sm font-semibold text-gray-300">Sources</h3>
        <ul className="text-sm text-gray-400 mt-1 space-y-1">
      {citedSources.map((s) => (
        <li key={s.id}>[{s.id}] {s.title}</li>
      ))}
      </ul>
      </>
      )}
    </main>
  );
}
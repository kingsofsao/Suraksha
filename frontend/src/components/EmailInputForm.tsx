import { useState } from "react";
import { postManualEmail, postSampleEmails } from "../api/client";

export default function EmailInputForm({ onSubmitted }: { onSubmitted: () => void }) {
  const [sender, setSender] = useState("");
  const [subject, setSubject] = useState("");
  const [body, setBody] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      await postManualEmail({ sender, subject, body });
      setSender("");
      setSubject("");
      setBody("");
      onSubmitted();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to submit email");
    } finally {
      setBusy(false);
    }
  };

  const handleLoadSamples = async () => {
    setError(null);
    setBusy(true);
    try {
      await postSampleEmails();
      onSubmitted();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load sample emails");
    } finally {
      setBusy(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="border border-slate-200 dark:border-slate-800 rounded-xl p-4 bg-white dark:bg-slate-900 space-y-3">
      <h3 className="font-semibold text-slate-900 dark:text-slate-100">Email Security Scanner</h3>
      <input
        className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm"
        placeholder="Sender email address"
        value={sender}
        onChange={(e) => setSender(e.target.value)}
        required
      />
      <input
        className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm"
        placeholder="Subject"
        value={subject}
        onChange={(e) => setSubject(e.target.value)}
        required
      />
      <textarea
        className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent px-3 py-2 text-sm min-h-[100px]"
        placeholder="Paste the email body here..."
        value={body}
        onChange={(e) => setBody(e.target.value)}
        required
      />
      {error && <p className="text-sm text-red-600 dark:text-red-400">{error}</p>}
      <div className="flex gap-2">
        <button
          type="submit"
          disabled={busy}
          className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-50"
        >
          Scan Email
        </button>
        <button
          type="button"
          onClick={handleLoadSamples}
          disabled={busy}
          className="px-4 py-2 rounded-lg border border-slate-300 dark:border-slate-700 text-sm font-medium text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800 disabled:opacity-50"
        >
          Load Sample Emails
        </button>
      </div>
    </form>
  );
}

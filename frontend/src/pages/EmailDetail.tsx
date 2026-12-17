import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { getEmail, submitFeedback } from "../api/client";
import type { EmailRecord } from "../types";
import RiskBadge from "../components/RiskBadge";

export default function EmailDetail() {
  const { id } = useParams();
  const [email, setEmail] = useState<EmailRecord | null>(null);
  const [notFound, setNotFound] = useState(false);
  const [feedbackSent, setFeedbackSent] = useState<string | null>(null);

  const load = () => {
    getEmail(Number(id))
      .then(setEmail)
      .catch(() => setNotFound(true));
  };

  useEffect(load, [id]);

  const handleFeedback = async (correct_label: string) => {
    if (!email) return;
    const updated = await submitFeedback(email.id, { correct_label });
    setEmail(updated);
    setFeedbackSent(correct_label);
  };

  if (notFound) {
    return (
      <div className="space-y-3">
        <p className="text-slate-600 dark:text-slate-300">Email not found.</p>
        <Link to="/emails" className="text-indigo-600 dark:text-indigo-400 text-sm">
          Back to All Emails
        </Link>
      </div>
    );
  }

  if (!email) return <p className="text-slate-500 dark:text-slate-400">Loading…</p>;

  return (
    <div className="max-w-3xl space-y-6">
      <div>
        <Link to="/emails" className="text-sm text-indigo-600 dark:text-indigo-400">
          ← Back to All Emails
        </Link>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100 mt-1">{email.subject}</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          From {email.sender} · {new Date(email.received_at).toLocaleString()}
        </p>
      </div>

      <div className="border border-slate-200 dark:border-slate-800 rounded-xl p-4 bg-white dark:bg-slate-900 whitespace-pre-wrap text-sm text-slate-700 dark:text-slate-200">
        {email.body}
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <Metric label="Classification" value={email.label} />
        <Metric label="Confidence" value={`${Math.round(email.label_confidence * 100)}%`} />
        <Metric label="Urgency" value={`${email.urgency} (${Math.round(email.urgency_confidence * 100)}%)`} />
        <div className="border border-slate-200 dark:border-slate-800 rounded-xl p-3 bg-white dark:bg-slate-900">
          <p className="text-xs text-slate-500 dark:text-slate-400">Risk Score</p>
          <div className="mt-1">
            <RiskBadge score={email.risk_score} level={email.risk_level} />
          </div>
        </div>
      </div>

      <Section title="Why this classification?">
        <ul className="list-disc pl-5 space-y-1 text-sm text-slate-700 dark:text-slate-200">
          {email.reasons.map((r, i) => (
            <li key={i}>{r}</li>
          ))}
        </ul>
      </Section>

      <Section title="Suspicious indicators">
        <ul className="list-disc pl-5 space-y-1 text-sm text-slate-700 dark:text-slate-200">
          {email.indicators.map((r, i) => (
            <li key={i}>{r}</li>
          ))}
        </ul>
      </Section>

      <Section title="Recommended action">
        <p className="text-sm text-slate-700 dark:text-slate-200">{email.recommended_action}</p>
      </Section>

      <Section title="Notification decision">
        <p className="text-sm text-slate-700 dark:text-slate-200">
          <span className="font-semibold">{email.notification_action}</span> — {email.notification_reason}
        </p>
      </Section>

      <Section title="Is this classification wrong?">
        <div className="flex gap-2 flex-wrap">
          {["Safe", "Suspicious", "Phishing", "Spam"].map((l) => (
            <button
              key={l}
              onClick={() => handleFeedback(l)}
              className="px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 text-sm hover:bg-slate-50 dark:hover:bg-slate-800"
            >
              Mark as {l}
            </button>
          ))}
        </div>
        {feedbackSent && (
          <p className="text-xs text-emerald-600 dark:text-emerald-400 mt-2">
            Thanks, recorded your feedback ("{feedbackSent}") for future model improvement.
          </p>
        )}
      </Section>
    </div>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="border border-slate-200 dark:border-slate-800 rounded-xl p-3 bg-white dark:bg-slate-900">
      <p className="text-xs text-slate-500 dark:text-slate-400">{label}</p>
      <p className="text-sm font-semibold text-slate-900 dark:text-slate-100 mt-1">{value}</p>
    </div>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div>
      <h2 className="text-sm font-semibold text-slate-900 dark:text-slate-100 mb-2">{title}</h2>
      {children}
    </div>
  );
}

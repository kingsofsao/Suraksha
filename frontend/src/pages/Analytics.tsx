import { useState } from "react";
import { getAnalytics, getModelPerformance } from "../api/client";
import { usePolling } from "../hooks/usePolling";
import type { AnalyticsSummary, ModelPerformance } from "../types";

function BarRow({ label, count, total, color }: { label: string; count: number; total: number; color: string }) {
  const pct = total > 0 ? Math.round((count / total) * 100) : 0;
  return (
    <div className="flex items-center gap-3">
      <span className="w-28 text-sm text-slate-600 dark:text-slate-300 shrink-0">{label}</span>
      <div className="flex-1 h-3 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
        <div className={`h-full ${color}`} style={{ width: `${pct}%` }} />
      </div>
      <span className="w-10 text-xs text-slate-500 dark:text-slate-400 text-right">{count}</span>
    </div>
  );
}

export default function Analytics() {
  const [analytics, setAnalytics] = useState<AnalyticsSummary | null>(null);
  const [perf, setPerf] = useState<ModelPerformance | null>(null);

  usePolling(async () => {
    const [a, p] = await Promise.all([getAnalytics(), getModelPerformance()]);
    setAnalytics(a);
    setPerf(p);
  }, 5000);

  if (!analytics) return <p className="text-slate-500 dark:text-slate-400">Loading…</p>;

  const colors: Record<string, string> = {
    Safe: "bg-emerald-500",
    Suspicious: "bg-orange-500",
    Phishing: "bg-red-500",
    Spam: "bg-slate-400",
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100">AI Analytics</h1>

      <section className="border border-slate-200 dark:border-slate-800 rounded-xl p-4 bg-white dark:bg-slate-900">
        <h2 className="font-semibold text-slate-900 dark:text-slate-100 mb-3">Threat Distribution</h2>
        <div className="space-y-2">
          {Object.entries(analytics.by_label).map(([label, count]) => (
            <BarRow key={label} label={label} count={count} total={analytics.total} color={colors[label] ?? "bg-indigo-500"} />
          ))}
        </div>
      </section>

      <section className="border border-slate-200 dark:border-slate-800 rounded-xl p-4 bg-white dark:bg-slate-900">
        <h2 className="font-semibold text-slate-900 dark:text-slate-100 mb-3">Urgency Breakdown</h2>
        <div className="space-y-2">
          {Object.entries(analytics.by_urgency).map(([u, count]) => (
            <BarRow key={u} label={u} count={count} total={analytics.total} color="bg-indigo-500" />
          ))}
        </div>
      </section>

      <section className="border border-slate-200 dark:border-slate-800 rounded-xl p-4 bg-white dark:bg-slate-900">
        <h2 className="font-semibold text-slate-900 dark:text-slate-100 mb-3">Notification Decisions</h2>
        <div className="space-y-2">
          {Object.entries(analytics.by_notification_action).map(([a, count]) => (
            <BarRow key={a} label={a} count={count} total={analytics.total} color="bg-purple-500" />
          ))}
        </div>
      </section>

      <section className="border border-slate-200 dark:border-slate-800 rounded-xl p-4 bg-white dark:bg-slate-900">
        <h2 className="font-semibold text-slate-900 dark:text-slate-100 mb-3">Model Performance (held-out test split)</h2>
        {!perf?.available && <p className="text-sm text-slate-500 dark:text-slate-400">{perf?.message ?? "Loading…"}</p>}
        {perf?.available && perf.metrics && (
          <div className="grid md:grid-cols-2 gap-4">
            {Object.entries(perf.metrics).map(([dimension, m]) => (
              <div key={dimension} className="border border-slate-200 dark:border-slate-800 rounded-lg p-3">
                <p className="text-sm font-semibold text-slate-900 dark:text-slate-100 capitalize">{dimension} model</p>
                <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
                  precision {m.precision.toFixed(2)} · recall {m.recall.toFixed(2)} · F1 {m.f1.toFixed(2)} (n={m.test_size})
                </p>
                <p className="text-xs text-slate-400 mt-2">Confusion matrix (rows=actual, cols=predicted): {m.labels.join(", ")}</p>
                <pre className="text-xs mt-1 overflow-x-auto text-slate-600 dark:text-slate-300">
                  {m.confusion_matrix.map((row) => row.join("\t")).join("\n")}
                </pre>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

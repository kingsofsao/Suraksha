import { useState } from "react";
import { ShieldAlert, Trash2, AlertTriangle, ShieldCheck, Clock3, Mail } from "lucide-react";
import { getAnalytics, getEmails } from "../api/client";
import { usePolling } from "../hooks/usePolling";
import type { AnalyticsSummary, EmailRecord } from "../types";
import EmailInputForm from "../components/EmailInputForm";
import SimulationControls from "../components/SimulationControls";
import EmailCard from "../components/EmailCard";

const STAT_CARDS: { key: keyof AnalyticsSummary; label: string; icon: any; color: string }[] = [
  { key: "total", label: "Total Analysed", icon: Mail, color: "text-slate-600 dark:text-slate-300" },
  { key: "safe", label: "Safe", icon: ShieldCheck, color: "text-emerald-600 dark:text-emerald-400" },
  { key: "suspicious", label: "Suspicious", icon: AlertTriangle, color: "text-orange-600 dark:text-orange-400" },
  { key: "phishing", label: "Phishing", icon: ShieldAlert, color: "text-red-600 dark:text-red-400" },
  { key: "spam", label: "Spam", icon: Trash2, color: "text-slate-400 dark:text-slate-500" },
  { key: "urgent", label: "Urgent", icon: Clock3, color: "text-indigo-600 dark:text-indigo-400" },
];

export default function Dashboard() {
  const [analytics, setAnalytics] = useState<AnalyticsSummary | null>(null);
  const [recent, setRecent] = useState<EmailRecord[]>([]);

  const refresh = async () => {
    const [a, r] = await Promise.all([getAnalytics(), getEmails({ limit: 5 })]);
    setAnalytics(a);
    setRecent(r);
  };

  usePolling(refresh, 3000);

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100">Dashboard</h1>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
        {STAT_CARDS.map(({ key, label, icon: Icon, color }) => (
          <div key={key} className="border border-slate-200 dark:border-slate-800 rounded-xl p-4 bg-white dark:bg-slate-900">
            <Icon className={color} size={20} />
            <p className="mt-2 text-2xl font-bold text-slate-900 dark:text-slate-100">{analytics ? (analytics as any)[key] : "–"}</p>
            <p className="text-xs text-slate-500 dark:text-slate-400">{label}</p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <EmailInputForm onSubmitted={refresh} />
        <SimulationControls onTick={refresh} />
      </div>

      <div>
        <h2 className="text-lg font-semibold text-slate-900 dark:text-slate-100 mb-3">Recent Analysis</h2>
        <div className="space-y-3">
          {recent.length === 0 && (
            <p className="text-sm text-slate-500 dark:text-slate-400">No emails analysed yet — scan one above or load sample emails.</p>
          )}
          {recent.map((e) => (
            <EmailCard key={e.id} email={e} />
          ))}
        </div>
      </div>
    </div>
  );
}

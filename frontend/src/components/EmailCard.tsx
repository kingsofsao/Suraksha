import { Link } from "react-router-dom";
import { ShieldAlert, AlertTriangle, Star, Inbox, Trash2 } from "lucide-react";
import type { EmailRecord } from "../types";
import RiskBadge from "./RiskBadge";

const ACTION_META: Record<string, { label: string; icon: any; color: string }> = {
  security_alert: { label: "Security Alert", icon: ShieldAlert, color: "text-red-600 dark:text-red-400" },
  warning: { label: "Warning", icon: AlertTriangle, color: "text-orange-600 dark:text-orange-400" },
  priority: { label: "Priority", icon: Star, color: "text-indigo-600 dark:text-indigo-400" },
  normal: { label: "Normal Inbox", icon: Inbox, color: "text-slate-500 dark:text-slate-400" },
  spam_folder: { label: "Spam Folder", icon: Trash2, color: "text-slate-400 dark:text-slate-500" },
};

export default function EmailCard({ email }: { email: EmailRecord }) {
  const meta = ACTION_META[email.notification_action] ?? ACTION_META.normal;
  const Icon = meta.icon;

  return (
    <Link
      to={`/emails/${email.id}`}
      className="block border border-slate-200 dark:border-slate-800 rounded-xl p-4 bg-white dark:bg-slate-900 hover:shadow-md transition-shadow"
    >
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-sm font-semibold text-slate-900 dark:text-slate-100 truncate">{email.subject}</p>
          <p className="text-xs text-slate-500 dark:text-slate-400 truncate">{email.sender}</p>
        </div>
        <div className={`flex items-center gap-1 text-xs font-medium shrink-0 ${meta.color}`}>
          <Icon size={14} />
          {meta.label}
        </div>
      </div>
      <p className="mt-2 text-sm text-slate-600 dark:text-slate-300 line-clamp-2">{email.body}</p>
      <div className="mt-3 flex flex-wrap items-center gap-2">
        <span className="px-2 py-0.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200">
          {email.label}
        </span>
        <span className="px-2 py-0.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200">
          Urgency: {email.urgency}
        </span>
        <RiskBadge score={email.risk_score} level={email.risk_level} />
      </div>
    </Link>
  );
}

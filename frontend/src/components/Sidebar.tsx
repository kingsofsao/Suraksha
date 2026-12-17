import { NavLink } from "react-router-dom";
import { ShieldCheck, LayoutDashboard, Mail, AlertTriangle, Trash2, Clock3, BarChart3, Settings as SettingsIcon } from "lucide-react";

const links = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard, end: true },
  { to: "/emails", label: "All Emails", icon: Mail },
  { to: "/phishing", label: "Phishing Detection", icon: AlertTriangle },
  { to: "/spam", label: "Spam Detection", icon: Trash2 },
  { to: "/urgent", label: "Urgent Emails", icon: Clock3 },
  { to: "/analytics", label: "AI Analytics", icon: BarChart3 },
  { to: "/settings", label: "Settings", icon: SettingsIcon },
];

export default function Sidebar() {
  return (
    <aside className="w-64 shrink-0 h-screen sticky top-0 border-r border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 flex flex-col">
      <div className="flex items-center gap-2 px-5 py-5 border-b border-slate-200 dark:border-slate-800">
        <ShieldCheck className="text-indigo-600 dark:text-indigo-400" size={26} />
        <span className="font-bold text-lg text-slate-900 dark:text-slate-100">MailGuard AI</span>
      </div>
      <nav className="flex-1 px-3 py-4 space-y-1">
        {links.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? "bg-indigo-50 text-indigo-700 dark:bg-indigo-500/10 dark:text-indigo-300"
                  : "text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
              }`
            }
          >
            <Icon size={18} />
            {label}
          </NavLink>
        ))}
      </nav>
      <div className="px-5 py-4 text-xs text-slate-400 border-t border-slate-200 dark:border-slate-800">
        Explainable phishing &amp; spam detection — zero-budget prototype
      </div>
    </aside>
  );
}

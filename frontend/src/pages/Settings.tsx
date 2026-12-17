import { useState } from "react";
import { Moon, Sun } from "lucide-react";
import { useTheme } from "../context/ThemeContext";
import { getSimulationStatus } from "../api/client";
import { usePolling } from "../hooks/usePolling";
import type { SimulationStatus } from "../types";

export default function Settings() {
  const { theme, toggleTheme } = useTheme();
  const [simStatus, setSimStatus] = useState<SimulationStatus | null>(null);

  usePolling(async () => {
    try {
      setSimStatus(await getSimulationStatus());
    } catch {
      /* ignore */
    }
  }, 3000);

  return (
    <div className="max-w-xl space-y-6">
      <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100">Settings</h1>

      <section className="border border-slate-200 dark:border-slate-800 rounded-xl p-4 bg-white dark:bg-slate-900 flex items-center justify-between">
        <div>
          <h2 className="font-semibold text-slate-900 dark:text-slate-100">Appearance</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400">Switch between light and dark mode.</p>
        </div>
        <button
          onClick={toggleTheme}
          className="flex items-center gap-2 px-3 py-2 rounded-lg border border-slate-300 dark:border-slate-700 text-sm"
        >
          {theme === "light" ? <Moon size={16} /> : <Sun size={16} />}
          {theme === "light" ? "Dark mode" : "Light mode"}
        </button>
      </section>

      <section className="border border-slate-200 dark:border-slate-800 rounded-xl p-4 bg-white dark:bg-slate-900">
        <h2 className="font-semibold text-slate-900 dark:text-slate-100">Simulation status</h2>
        <p className="text-sm text-slate-600 dark:text-slate-300 mt-1">
          {simStatus ? (simStatus.running ? `Running — ${simStatus.messages_generated} email(s) generated` : "Stopped") : "Loading…"}
        </p>
        <p className="text-xs text-slate-400 mt-1">Start or stop the simulation from the Dashboard.</p>
      </section>

      <section className="border border-slate-200 dark:border-slate-800 rounded-xl p-4 bg-white dark:bg-slate-900">
        <h2 className="font-semibold text-slate-900 dark:text-slate-100">Gmail Connection</h2>
        <p className="text-sm text-slate-600 dark:text-slate-300 mt-1">
          Not connected. Real Gmail OAuth integration is planned for a future version — the backend's ingestion
          interface already has a seam for it (<code>app/ingestion/gmail.py</code>), but no Gmail credentials are
          required to use this prototype.
        </p>
      </section>

      <section className="border border-slate-200 dark:border-slate-800 rounded-xl p-4 bg-white dark:bg-slate-900">
        <h2 className="font-semibold text-slate-900 dark:text-slate-100">Zero-Budget</h2>
        <p className="text-sm text-slate-600 dark:text-slate-300 mt-1">
          This entire app runs locally with free, open-source dependencies only — no paid APIs, subscriptions, or
          mandatory cloud services.
        </p>
      </section>
    </div>
  );
}

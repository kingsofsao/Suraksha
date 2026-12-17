import { useState } from "react";
import { Play, Square } from "lucide-react";
import { startSimulation, stopSimulation, getSimulationStatus } from "../api/client";
import { usePolling } from "../hooks/usePolling";
import type { SimulationStatus } from "../types";

export default function SimulationControls({ onTick }: { onTick: () => void }) {
  const [status, setStatus] = useState<SimulationStatus>({ running: false, messages_generated: 0 });
  const [error, setError] = useState<string | null>(null);

  usePolling(async () => {
    try {
      const s = await getSimulationStatus();
      setStatus(s);
      onTick();
    } catch {
      /* backend may still be starting up */
    }
  }, 2000);

  const handleStart = async () => {
    setError(null);
    try {
      await startSimulation(5);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not start simulation");
    }
  };

  const handleStop = async () => {
    setError(null);
    try {
      await stopSimulation();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not stop simulation");
    }
  };

  return (
    <div className="border border-slate-200 dark:border-slate-800 rounded-xl p-4 bg-white dark:bg-slate-900 flex items-center justify-between gap-4">
      <div>
        <h3 className="font-semibold text-slate-900 dark:text-slate-100">Live Simulation</h3>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          {status.running ? `Running — ${status.messages_generated} email(s) generated so far` : "Stopped"}
        </p>
        {error && <p className="text-xs text-red-600 dark:text-red-400 mt-1">{error}</p>}
      </div>
      {status.running ? (
        <button
          onClick={handleStop}
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-red-600 text-white text-sm font-medium hover:bg-red-700"
        >
          <Square size={16} /> Stop
        </button>
      ) : (
        <button
          onClick={handleStart}
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-emerald-600 text-white text-sm font-medium hover:bg-emerald-700"
        >
          <Play size={16} /> Start Simulation
        </button>
      )}
    </div>
  );
}

import type { RiskLevel } from "../types";

const STYLES: Record<RiskLevel, string> = {
  Low: "bg-emerald-100 text-emerald-700 dark:bg-emerald-500/10 dark:text-emerald-300",
  Moderate: "bg-amber-100 text-amber-700 dark:bg-amber-500/10 dark:text-amber-300",
  High: "bg-orange-100 text-orange-700 dark:bg-orange-500/10 dark:text-orange-300",
  Critical: "bg-red-100 text-red-700 dark:bg-red-500/10 dark:text-red-300",
};

export default function RiskBadge({ score, level }: { score: number; level: RiskLevel }) {
  return (
    <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-semibold ${STYLES[level]}`}>
      {level} · {score}/100
    </span>
  );
}

import { useEffect, useState } from "react";
import { getEmails } from "../api/client";
import { usePolling } from "../hooks/usePolling";
import type { EmailRecord } from "../types";
import EmailCard from "../components/EmailCard";

interface Props {
  title: string;
  fixedLabel?: string;
  fixedUrgency?: "Urgent" | "Critical";
}

export default function EmailList({ title, fixedLabel, fixedUrgency }: Props) {
  const [emails, setEmails] = useState<EmailRecord[]>([]);
  const [urgencyFilter, setUrgencyFilter] = useState<string>("");
  const [labelFilter, setLabelFilter] = useState<string>("");
  const [search, setSearch] = useState<string>("");

  const refresh = async () => {
    if (fixedUrgency) {
      const [urgent, critical] = await Promise.all([
        getEmails({ urgency: "Urgent", search: search || undefined, limit: 100 }),
        getEmails({ urgency: "Critical", search: search || undefined, limit: 100 }),
      ]);
      const merged = [...urgent, ...critical].sort((a, b) => b.id - a.id);
      setEmails(merged);
      return;
    }
    const data = await getEmails({
      label: fixedLabel || labelFilter || undefined,
      urgency: urgencyFilter || undefined,
      search: search || undefined,
      limit: 100,
    });
    setEmails(data);
  };

  usePolling(refresh, 4000);
  useEffect(() => {
    refresh();
  }, [search, labelFilter, urgencyFilter]);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100">{title}</h1>
        <div className="flex gap-2 items-center">
          <input
            type="text"
            placeholder="Search sender or subject..."
            className="rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent text-sm px-2 py-1"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          {!fixedLabel && !fixedUrgency && (
            <>
            <select
              className="rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent text-sm px-2 py-1"
              value={labelFilter}
              onChange={(e) => setLabelFilter(e.target.value)}
            >
              <option value="">All labels</option>
              <option value="Safe">Safe</option>
              <option value="Suspicious">Suspicious</option>
              <option value="Phishing">Phishing</option>
              <option value="Spam">Spam</option>
            </select>
            <select
              className="rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent text-sm px-2 py-1"
              value={urgencyFilter}
              onChange={(e) => setUrgencyFilter(e.target.value)}
            >
              <option value="">All urgency</option>
              <option value="Critical">Critical</option>
              <option value="Urgent">Urgent</option>
              <option value="Normal">Normal</option>
            </select>
            </>
          )}
        </div>
      </div>
      <div className="space-y-3">
        {emails.length === 0 && <p className="text-sm text-slate-500 dark:text-slate-400">No emails found.</p>}
        {emails.map((e) => (
          <EmailCard key={e.id} email={e} />
        ))}
      </div>
    </div>
  );
}

import type { AnalyticsSummary, EmailRecord, ModelPerformance, SimulationStatus } from "../types";

const BASE_URL = (import.meta as any).env?.VITE_API_BASE_URL || "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`${res.status} ${res.statusText}: ${body}`);
  }
  return res.json() as Promise<T>;
}

export function getEmails(
  filters: { label?: string; urgency?: string; search?: string; limit?: number } = {}
) {
  const params = new URLSearchParams();
  if (filters.label) params.set("label", filters.label);
  if (filters.urgency) params.set("urgency", filters.urgency);
  if (filters.search) params.set("search", filters.search);
  if (filters.limit) params.set("limit", String(filters.limit));
  const qs = params.toString();
  return request<EmailRecord[]>(`/api/emails${qs ? `?${qs}` : ""}`);
}

export function getEmail(id: number) {
  return request<EmailRecord>(`/api/emails/${id}`);
}

export function postManualEmail(payload: { sender: string; subject: string; body: string }) {
  return request<EmailRecord>("/api/emails", { method: "POST", body: JSON.stringify(payload) });
}

export function postSampleEmails() {
  return request<EmailRecord[]>("/api/emails/sample", { method: "POST" });
}

export function submitFeedback(id: number, payload: { correct_label?: string; note?: string }) {
  return request<EmailRecord>(`/api/emails/${id}/feedback`, { method: "POST", body: JSON.stringify(payload) });
}

export function getAnalytics() {
  return request<AnalyticsSummary>("/api/analytics");
}

export function getModelPerformance() {
  return request<ModelPerformance>("/api/analytics/model-performance");
}

export function startSimulation(intervalSeconds: number) {
  return request<{ running: boolean }>("/api/simulation/start", {
    method: "POST",
    body: JSON.stringify({ interval_seconds: intervalSeconds }),
  });
}

export function stopSimulation() {
  return request<{ running: boolean }>("/api/simulation/stop", { method: "POST" });
}

export function getSimulationStatus() {
  return request<SimulationStatus>("/api/simulation/status");
}

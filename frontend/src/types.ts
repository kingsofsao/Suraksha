export type Label = "Safe" | "Suspicious" | "Phishing" | "Spam";
export type Urgency = "Critical" | "Urgent" | "Normal";
export type RiskLevel = "Low" | "Moderate" | "High" | "Critical";
export type NotificationAction = "security_alert" | "warning" | "priority" | "normal" | "spam_folder";

export interface EmailRecord {
  id: number;
  source: string;
  sender: string;
  subject: string;
  body: string;
  received_at: string;
  label: Label;
  label_confidence: number;
  risk_score: number;
  risk_level: RiskLevel;
  urgency: Urgency;
  urgency_confidence: number;
  reasons: string[];
  indicators: string[];
  recommended_action: string;
  notification_action: NotificationAction;
  notification_reason: string;
  user_feedback: string | null;
  created_at: string;
}

export interface AnalyticsSummary {
  total: number;
  safe: number;
  suspicious: number;
  phishing: number;
  spam: number;
  urgent: number;
  by_label: Record<string, number>;
  by_urgency: Record<string, number>;
  by_notification_action: Record<string, number>;
  by_risk_level: Record<string, number>;
}

export interface ModelPerformance {
  available: boolean;
  message?: string;
  metrics?: Record<
    string,
    {
      precision: number;
      recall: number;
      f1: number;
      confusion_matrix: number[][];
      labels: string[];
      test_size: number;
    }
  >;
}

export interface SimulationStatus {
  running: boolean;
  messages_generated: number;
}

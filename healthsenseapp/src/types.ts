export type Risk = { name: string; evidence?: string; severity?: "low" | "medium" | "high" };
export type CareGap = { name: string; why?: string };
export type NextBestAction = { action: string; priority: "low" | "medium" | "high"; due: string };

export type Patient = {
  patient_id: string;
  name: string;
  summary?: string;
  risk_score?: number;
  risks?: Risk[];
  care_gaps?: CareGap[];
  next_best_actions?: NextBestAction[];
};

export type Recommendation = {
  patient_id: string;
  name: string;
  plan: string;
};


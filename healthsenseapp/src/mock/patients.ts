import type { Patient, Recommendation } from "@/types";

export const MOCK_PATIENTS: Patient[] = [
  {
    patient_id: "p-1001",
    name: "Jane Smith",
    summary: "Jane Smith: 56 y/o, A1c 7.2%, LDL 142, BP 148/92, BMI 31.2",
    risk_score: 6,
    risks: [
      { name: "Elevated blood pressure", evidence: "BP 148/92", severity: "high" },
      { name: "Elevated LDL cholesterol", evidence: "LDL 142 mg/dL", severity: "medium" }
    ],
    care_gaps: [
      { name: "Overdue wellness visit", why: "Last visit 420 days ago" },
      { name: "Diabetes management follow-up", why: "A1c 7.2%" }
    ],
    next_best_actions: [
      { action: "Schedule wellness visit", priority: "high", due: "2025-10-15" },
      { action: "Order A1c recheck", priority: "medium", due: "2025-11-01" }
    ]
  },
  {
    patient_id: "p-1002",
    name: "Robert Chen",
    summary: "Robert Chen: 49 y/o, A1c 5.9%, LDL 118, BP 132/84, BMI 27.1",
    risk_score: 3,
    risks: [{ name: "Prediabetes — elevated A1c", evidence: "A1c 5.9%", severity: "low" }],
    care_gaps: [{ name: "Prediabetes lifestyle counseling", why: "A1c 5.9%" }],
    next_best_actions: [{ action: "Lifestyle program enrollment", priority: "medium", due: "2025-10-25" }]
  }
];

export const MOCK_RECS: Recommendation[] = [
  { patient_id: "p-1001", name: "Jane Smith", plan: "Start with a wellness visit and order an A1c recheck within 30 days." },
  { patient_id: "p-1002", name: "Robert Chen", plan: "Enroll in a lifestyle coaching program and recheck A1c in 3–6 months." }
];


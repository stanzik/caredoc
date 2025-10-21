import React, { useContext, useEffect, useState } from "react";
import type { Patient, Recommendation } from "@/types";
import { ApiContext } from "@/lib/api";

const Section: React.FC<{ title: string }> = ({ title, children }) => (
  <div className="vstack" style={{ marginBottom: 16 }}>
    <div style={{ fontWeight: 700 }}>{title}</div>
    <div className="vstack" style={{ gap: 8 }}>{children}</div>
  </div>
);

const PatientDetail: React.FC<{ patientId: string }> = ({ patientId }) => {
  const api = useContext(ApiContext);
  const [patient, setPatient] = useState<Patient | null>(null);
  const [rec, setRec] = useState<Recommendation | null>(null);
  const [loading, setLoading] = useState(true);

  async function load() {
    setLoading(true);
    const p = await api.getPatient(patientId);
    setPatient(p);
    const r = await api.getRecommendations(patientId);
    setRec(r);
    setLoading(false);
  }

  useEffect(() => { load(); }, [patientId]);

  if (loading) return <div style={{ color: "#a6b0d6" }}>Loading…</div>;
  if (!patient) return <div style={{ color: "#a6b0d6" }}>No patient found.</div>;

  return (
    <div className="vstack">
      <div className="hstack" style={{ justifyContent: "space-between" }}>
        <div>
          <div style={{ fontSize: 18, fontWeight: 700 }}>{patient.name}</div>
          <div style={{ color: "#a6b0d6" }}>{patient.patient_id}</div>
        </div>
        {typeof patient.risk_score === "number" && (
          <span className="badge">Risk score: {patient.risk_score}</span>
        )}
      </div>

      {patient.summary && <div className="card">{patient.summary}</div>}

      <div className="grid-2">
        <Section title="Risks">
          {(patient.risks ?? []).length ? (
            (patient.risks ?? []).map((r, i) => (
              <div key={i} className="card">
                <strong>{r.name}</strong>
                <div style={{ color: "#a6b0d6" }}>{r.evidence}</div>
                {r.severity && <span className="badge" style={{ marginTop: 6 }}>Severity: {r.severity}</span>}
              </div>
            ))
          ) : <div style={{ color: "#a6b0d6" }}>None</div>}
        </Section>

        <Section title="Care Gaps">
          {(patient.care_gaps ?? []).length ? (
            (patient.care_gaps ?? []).map((g, i) => (
              <div key={i} className="card">
                <strong>{g.name}</strong>
                <div style={{ color: "#a6b0d6" }}>{g.why}</div>
              </div>
            ))
          ) : <div style={{ color: "#a6b0d6" }}>None</div>}
        </Section>
      </div>

      <Section title="Next Best Actions">
        {(patient.next_best_actions ?? []).length ? (
          (patient.next_best_actions ?? []).map((a, i) => (
            <div key={i} className="card">
              <strong>{a.action}</strong>
              <div className="hstack" style={{ gap: 8, color: "#a6b0d6" }}>
                <span className="badge">Priority: {a.priority}</span>
                <span className="badge">Due: {a.due}</span>
              </div>
            </div>
          ))
        ) : <div style={{ color: "#a6b0d6" }}>None</div>}
      </Section>

      <Section title="Recommendation">
        {rec ? (
          <div className="card">{rec.plan}</div>
        ) : (
          <div style={{ color: "#a6b0d6" }}>No recommendation available.</div>
        )}
      </Section>

      <div className="hstack" style={{ justifyContent: "flex-end" }}>
        <button className="button" onClick={load}>Refresh</button>
      </div>
    </div>
  );
};

export default PatientDetail;


import React, { useContext, useEffect, useMemo, useState } from "react";
import { ApiContext } from "@/lib/api";
import type { Patient } from "@/types";
import WarningBanner from "./WarningBanner";
import PatientDetail from "./PatientDetail";
import { mean, median } from "@/lib/utils";

type Props = { onLogout: () => void };

const Dashboard: React.FC<Props> = ({ onLogout }) => {
  const api = useContext(ApiContext);
  const [patients, setPatients] = useState<Patient[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [usingMock, setUsingMock] = useState(false);

  async function load() {
    setLoading(true);
    const data = await api.getPatients();
    setPatients(data);
    setUsingMock(api.usingMock);
    setLoading(false);
    if (!selectedId && data.length) setSelectedId(data[0].patient_id);
  }

  useEffect(() => { load(); /* on mount */ }, []);

  const riskStats = useMemo(() => {
    const scores = patients.map(p => p.risk_score ?? 0);
    return {
      mean: Number.isFinite(mean(scores)) ? mean(scores).toFixed(2) : "—",
      median: Number.isFinite(median(scores)) ? median(scores).toFixed(2) : "—",
      highRisk: scores.filter(s => s >= 5).length
    };
  }, [patients]);

  return (
    <div className="app-shell">
      <div className="header">
        <h2 style={{ margin: 0 }}>HealthSense Dashboard</h2>
        <div className="hstack" style={{ gap: 8 }}>
          <button className="button" onClick={load}>Sync</button>
          <button className="button" onClick={onLogout}>Logout</button>
        </div>
      </div>

      {usingMock && (
        <div style={{ marginBottom: 12 }}>
          <WarningBanner text="Using mock data because the API was unavailable." />
        </div>
      )}

      <div className="grid-2">
        <div className="panel vstack">
          <div className="hstack" style={{ justifyContent: "space-between" }}>
            <strong>Patients</strong>
            <span className="badge">Mean {riskStats.mean} • Median {riskStats.median} • High-risk {riskStats.highRisk}</span>
          </div>

          {loading ? (
            <div style={{ color: "#a6b0d6" }}>Loading…</div>
          ) : (
            <div className="list">
              {patients.map(p => (
                <button
                  key={p.patient_id}
                  className="card button"
                  style={{ textAlign: "left" }}
                  onClick={() => setSelectedId(p.patient_id)}
                >
                  <div style={{ fontWeight: 600 }}>{p.name}</div>
                  <div style={{ color: "#a6b0d6", fontSize: 14 }}>
                    {p.summary ?? "No summary"}
                  </div>
                </button>
              ))}
              {patients.length === 0 && <div style={{ color: "#a6b0d6" }}>No patients found.</div>}
            </div>
          )}
        </div>

        <div className="panel">
          {selectedId ? (
            <PatientDetail patientId={selectedId} />
          ) : (
            <div style={{ color: "#a6b0d6" }}>Select a patient to view details.</div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;


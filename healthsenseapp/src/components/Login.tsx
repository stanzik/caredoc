import React, { useContext, useState } from "react";
import { ApiContext } from "@/lib/api";
import { storeAuth } from "@/lib/auth";

type Props = {
  onAuth: (baseUrl: string, token: string) => void;
};

const Login: React.FC<Props> = ({ onAuth }) => {
  const api = useContext(ApiContext);
  const [baseUrl, setBaseUrl] = useState(localStorage.getItem("hs_base_url") || "");
  const [email, setEmail] = useState(localStorage.getItem("hs_email") || "");
  const [password, setPassword] = useState("");
  const [status, setStatus] = useState<null | string>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setStatus("Signing in…");
    api.setAuth(baseUrl, "");
    try {
      const token = await api.login(email, password);
      storeAuth(baseUrl, token, email);
      setStatus(api.usingMock ? "Signed in (mock mode: API unavailable)."
                              : "Signed in.");
      onAuth(baseUrl, token);
    } catch (err: any) {
      setStatus(err?.message || "Sign-in failed.");
    }
  }

  return (
    <div className="app-shell">
      <div className="panel vstack" style={{ maxWidth: 520, margin: "60px auto" }}>
        <div className="hstack" style={{ justifyContent: "space-between" }}>
          <h2 style={{ margin: 0 }}>HealthSense Login</h2>
          <span className="badge">Demo</span>
        </div>
        <form onSubmit={handleSubmit} className="vstack" style={{ gap: 10 }}>
          <input
            className="input"
            placeholder="API Base URL (e.g., https://api.example.com)"
            value={baseUrl}
            onChange={(e) => setBaseUrl(e.target.value)}
            required
          />
          <input
            className="input"
            placeholder="Email"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
          <input
            className="input"
            placeholder="Password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
          <div className="hstack" style={{ justifyContent: "space-between", marginTop: 6 }}>
            <button className="button" type="button" onClick={() => { setEmail("demo@healthsense.ai"); setPassword("demo123"); }}>
              Use demo creds
            </button>
            <button className="button primary" type="submit">Sign in</button>
          </div>
        </form>
        {status && <div style={{ color: "#a6b0d6" }}>{status}</div>}
        <div style={{ color: "#a6b0d6", fontSize: 13 }}>
          No backend? You can still sign in—app will use mock data automatically.
        </div>
      </div>
    </div>
  );
};

export default Login;


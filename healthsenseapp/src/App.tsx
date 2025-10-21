import React, { useEffect, useMemo, useState } from "react";
import Login from "./components/Login";
import Dashboard from "./components/Dashboard";
import { ApiClient, ApiContext } from "./lib/api";
import { getStoredAuth } from "./lib/auth";

const App: React.FC = () => {
  const [token, setToken] = useState<string | null>(null);
  const [baseUrl, setBaseUrl] = useState<string | null>(null);

  // Initialize from localStorage
  useEffect(() => {
    const a = getStoredAuth();
    if (a.token && a.baseUrl) {
      setToken(a.token);
      setBaseUrl(a.baseUrl);
    }
  }, []);

  const api = useMemo(() => {
    return new ApiClient(baseUrl ?? "", token ?? "");
  }, [baseUrl, token]);

  if (!token || !baseUrl) {
    return (
      <ApiContext.Provider value={api}>
        <Login onAuth={(b, t) => { setBaseUrl(b); setToken(t); }} />
      </ApiContext.Provider>
    );
  }

  return (
    <ApiContext.Provider value={api}>
      <Dashboard onLogout={() => { localStorage.clear(); setToken(null); setBaseUrl(null); }} />
    </ApiContext.Provider>
  );
};

export default App;


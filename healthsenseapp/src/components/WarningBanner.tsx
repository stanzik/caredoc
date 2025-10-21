import React from "react";

const WarningBanner: React.FC<{ text: string }> = ({ text }) => {
  return (
    <div
      className="hstack"
      style={{
        background: "rgba(247,185,85,0.12)",
        border: "1px solid rgba(247,185,85,0.4)",
        color: "#f7d9a2",
        padding: "8px 12px",
        borderRadius: 10
      }}
    >
      <span>⚠️</span>
      <div style={{ fontSize: 14 }}>{text}</div>
    </div>
  );
};

export default WarningBanner;


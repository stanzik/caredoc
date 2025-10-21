import React from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import "./styles.css";

// Console mini-tests: run only in dev
if (import.meta.env.DEV) {
  import("./lib/utils").then(({ mean, median }) => {
    console.group("Utils tests");
    const sample = [1, 2, 3, 4, 5];
    console.assert(mean(sample) === 3, "mean([1..5]) should be 3");
    console.assert(median(sample) === 3, "median([1..5]) should be 3");
    console.groupEnd();
  });
}

createRoot(document.getElementById("root")!).render(<App />);


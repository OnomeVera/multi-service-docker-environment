import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";

function App() {
  const [message, setMessage] = useState("Loading API response…");
  const [status, setStatus] = useState("Checking services…");
  useEffect(() => {
    fetch("/api/message")
      .then((r) => { if (!r.ok) throw new Error("API request failed"); return r.json(); })
      .then((data) => { setMessage(data.message); setStatus("Connected"); })
      .catch(() => { setMessage("Could not reach the API. Check Docker Compose logs."); setStatus("Connection error"); });
  }, []);
  return <main>
    <div className="eyebrow">DEVOPS TRAINING · EXERCISE 1.1</div>
    <h1>Multi-Service Docker Environment</h1>
    <p className="intro">A React frontend, Flask API and PostgreSQL database, monitored with Prometheus and Grafana.</p>
    <section className="panel">
      <div className="status"><span className={status === "Connected" ? "dot good" : "dot"} />{status}</div>
      <h2>Message from PostgreSQL</h2><p>{message}</p>
    </section>
    <section className="grid">
      <article><h3>Frontend</h3><p>React + Nginx</p></article>
      <article><h3>Backend</h3><p>Python Flask + Gunicorn</p></article>
      <article><h3>Database</h3><p>PostgreSQL 16</p></article>
    </section>
    <footer>Local lab · Containers · Health checks · Metrics · Structured logs</footer>
  </main>;
}
createRoot(document.getElementById("root")).render(<App />);

import { useEffect, useRef, useState } from "react";

// Set at build time by GitHub Actions. Locally it falls back to uvicorn on port 8000.
const API = (import.meta.env.VITE_API_URL || "http://localhost:8000/").replace(/\/?$/, "/");

const newSession = () => crypto.randomUUID().replace(/-/g, "");

export default function App() {
  const [cfg, setCfg] = useState(null);
  const [userId, setUserId] = useState("");
  const [sessionId, setSessionId] = useState(newSession);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const endRef = useRef(null);

  useEffect(() => {
    fetch(API + "config")
      .then((r) => r.json())
      .then((c) => {
        setCfg(c);
        setUserId(c.users[0]?.id || "");
        setMessages([{ role: "assistant", text: c.greeting }]);
        document.title = c.assistant_name;
      })
      .catch(() => setError("Cannot reach the API. Is the backend running?"));
  }, []);

  useEffect(() => endRef.current?.scrollIntoView({ behavior: "smooth" }), [messages, busy]);

  function switchUser(id) {
    // A new user gets a fresh conversation, so memory never mixes between users.
    setUserId(id);
    setSessionId(newSession());
    setMessages([{ role: "assistant", text: cfg.greeting }]);
  }

  async function send(e) {
    e.preventDefault();
    const text = input.trim();
    if (!text || busy) return;
    setInput("");
    setError("");
    setMessages((m) => [...m, { role: "user", text }]);
    setBusy(true);
    try {
      const r = await fetch(API + "chat", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ user_id: userId, session_id: sessionId, message: text }),
      });
      const data = await r.json();
      if (!r.ok) throw new Error(data.detail || "Request failed");
      setMessages((m) => [...m, { role: "assistant", text: data.reply, agent: data.agent }]);
    } catch (err) {
      setError(String(err.message || err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="app">
      <header>
        <h1>{cfg?.assistant_name || "Assistant"}</h1>
        {cfg && (
          <label>
            Signed in as{" "}
            <select value={userId} onChange={(e) => switchUser(e.target.value)}>
              {cfg.users.map((u) => (
                <option key={u.id} value={u.id}>{u.name}</option>
              ))}
            </select>
          </label>
        )}
      </header>

      <main>
        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.role}`}>
            <div className="bubble">{m.text}</div>
            {m.agent && <div className="agent">answered by: {m.agent}</div>}
          </div>
        ))}
        {busy && <div className="msg assistant"><div className="bubble typing">Thinking…</div></div>}
        {error && <div className="error">{error}</div>}
        <div ref={endRef} />
      </main>

      <form onSubmit={send}>
        <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Type a message…" autoFocus />
        <button disabled={busy || !input.trim()}>Send</button>
      </form>
    </div>
  );
}

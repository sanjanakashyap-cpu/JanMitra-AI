import { useEffect, useRef, useState } from "react";
import axios from "axios";
import { Send, Mic, Menu, RotateCcw, AlertCircle } from "lucide-react";

const API_URL = "http://127.0.0.1:8000";

const time = () => new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

const suggestions = [
  "What is PM-KISAN?",
  "Who is eligible for Ayushman Bharat?",
  "How to apply for Ujjwala Yojana?",
  "PMAY-G ke labh kya hain?",
];

export default function Chat({ language, prefill, onPrefillConsumed, onNavigate, onOpenMenu }) {
  const [messages, setMessages] = useState([
    { type: "bot", text: "Namaste! 🙏 I am JanMitra AI. Ask me about PM-KISAN, PM-JAY, PM Ujjwala Yojana or PMAY-G.", time: time() },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [sources, setSources] = useState([]);
  const [error, setError] = useState("");
  const bottomRef = useRef(null);
  const consumed = useRef(null);

  async function sendMessage(question) {
    const trimmed = (question || "").trim();
    if (!trimmed || loading) return;
    setMessages((prev) => [...prev, { type: "user", text: trimmed, time: time() }]);
    setInput("");
    setLoading(true);
    setError("");
    setSources([]);
    try {
      const resp = await axios.get(`${API_URL}/test`, { params: { query: trimmed, language } });
      setMessages((prev) => [...prev, { type: "bot", text: resp.data.response || "Sorry, I could not find a suitable answer.", time: time() }]);
      if (resp.data.sources) setSources(resp.data.sources);
    } catch (e) {
      console.error("Backend connection error:", e);
      setError("Could not connect to the backend. Please check that the server is running.");
      setMessages((prev) => [...prev, { type: "bot", text: "Sorry, I couldn't connect to JanMitra AI right now.", time: time(), error: true }]);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (prefill && consumed.current !== prefill) {
      consumed.current = prefill;
      setInput(prefill);
      sendMessage(prefill);
      onPrefillConsumed?.();
    }
  }, [prefill]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  return (
    <div className="page chat-page">
      <header className="page-header mobile-header">
        <button className="icon-btn menu-btn" onClick={onOpenMenu} aria-label="Open menu"><Menu size={20} /></button>
        <div><h2>Chat Assistant</h2><p>Ask anything about government welfare schemes</p></div>
        <button className="icon-btn" onClick={() => { setMessages([{ type: "bot", text: "Namaste! 🙏 I am JanMitra AI. Ask me about PM-KISAN, PM-JAY, PM Ujjwala Yojana or PMAY-G.", time: time() }]); setSources([]); setError(""); }} title="New conversation" aria-label="New conversation"><RotateCcw size={18} /></button>
      </header>

      <div className="chat-shell">
        <div className="chat-toolbar">
          <div><strong>Conversation</strong><small>Answers are sourced from official scheme PDFs</small></div>
          <span className={`status-pill ${loading ? "status-busy" : "status-ready"}`}>
            {loading ? "● Thinking…" : "● Ready"}
          </span>
        </div>

        <div className="chat-thread">
          {messages.map((m, i) => (
            <div className={`chat-row ${m.type}`} key={i}>
              {m.type === "bot" && <span className="bot-avatar" aria-hidden="true">🤖</span>}
              <div className="chat-bubble-wrap">
                <div className={`chat-bubble ${m.error ? "bubble-error" : ""}`}>{m.text}</div>
                <small className="chat-time">{m.time}</small>
              </div>
            </div>
          ))}
          {loading && (
            <div className="chat-row bot">
              <span className="bot-avatar" aria-hidden="true">🤖</span>
              <div className="typing"><span /><span /><span /></div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        {sources.length > 0 && (
          <div className="chat-sources">
            <strong>📚 Sources</strong>
            {sources.map((s, i) => (
              <span key={i}>{typeof s === "string" ? s : `${s.source} · page ${s.page}`}</span>
            ))}
          </div>
        )}
        {error && <div className="inline-error"><AlertCircle size={16} /> {error}</div>}

        <div className="suggestions">
          {suggestions.map((q) => (
            <button key={q} onClick={() => sendMessage(q)} disabled={loading}>{q}</button>
          ))}
        </div>

        <form className="chat-input-row" onSubmit={(e) => { e.preventDefault(); sendMessage(input); }}>
          <button type="button" className="icon-btn" onClick={() => onNavigate("voice")} title="Ask with voice" aria-label="Ask with voice"><Mic size={19} /></button>
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about a government scheme..."
            aria-label="Your question"
            disabled={loading}
          />
          <button className="btn btn-primary send-btn" type="submit" disabled={loading || !input.trim()} aria-label="Send message">
            <Send size={18} /> Send
          </button>
        </form>
      </div>
    </div>
  );
}

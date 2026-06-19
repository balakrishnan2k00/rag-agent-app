import { useState, useRef, useEffect } from "react";
import { sendMessage } from "../api";

const ROUTE_LABELS = {
  needs_docs: "Searched documents",
  needs_math: "Used calculator",
  general_knowledge: "General knowledge",
};

export default function ChatWindow({ agent, messages, onMessagesChange }) {
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState(null);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  async function handleSend() {
    const text = input.trim();
    if (!text || sending) return;

    const userMessage = { role: "user", content: text };
    const nextMessages = [...messages, userMessage];
    onMessagesChange(nextMessages);
    setInput("");
    setError(null);
    setSending(true);

    try {
      const result = await sendMessage(agent.id, text);
      onMessagesChange([
        ...nextMessages,
        { role: "assistant", content: result.answer, route: result.route },
      ]);
    } catch (err) {
      setError(err.message);
    } finally {
      setSending(false);
    }
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  }

  return (
    <div className="chat-window">
      <div className="chat-header">
        <span className="chat-header-name">{agent.name}</span>
        <span className="chat-header-behavior">{agent.behavior}</span>
      </div>

      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="chat-empty">Ask {agent.name} something to get started.</div>
        )}

        {messages.map((m, i) => (
          <div key={i} className={`chat-bubble chat-bubble-${m.role}`}>
            {m.role === "assistant" && m.route && (
              <div className="chat-route-badge">{ROUTE_LABELS[m.route] || m.route}</div>
            )}
            <div className="chat-bubble-content">{m.content}</div>
          </div>
        ))}

        {sending && (
          <div className="chat-bubble chat-bubble-assistant">
            <div className="chat-bubble-content chat-thinking">Thinking…</div>
          </div>
        )}

        {error && <div className="chat-error">Error: {error}</div>}

        <div ref={bottomRef} />
      </div>

      <div className="chat-input-row">
        <textarea
          className="chat-input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={`Message ${agent.name}…`}
          rows={1}
        />
        <button className="chat-send" onClick={handleSend} disabled={sending || !input.trim()}>
          Send
        </button>
      </div>
    </div>
  );
}

import { useState, useEffect } from "react";
import Sidebar from "./components/Sidebar";
import ChatWindow from "./components/ChatWindow";
import { fetchAgents } from "./api";
import "./App.css";

export default function App() {
  const [agents, setAgents] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState(null);

  // messagesByAgent: { [agentId]: [{role, content, route?}] }
  // In-memory only — resets on page reload, intentionally (no persistence yet).
  const [messagesByAgent, setMessagesByAgent] = useState({});

  useEffect(() => {
    fetchAgents()
      .then((data) => {
        setAgents(data);
        if (data.length > 0) setSelectedId(data[0].id);
      })
      .catch((err) =>
        setLoadError(
          `Couldn't reach the backend (${err.message}). Is it running on localhost:8000?`
        )
      )
      .finally(() => setLoading(false));
  }, []);

  const selectedAgent = agents.find((a) => a.id === selectedId);

  function handleMessagesChange(agentId, newMessages) {
    setMessagesByAgent((prev) => ({ ...prev, [agentId]: newMessages }));
  }

  return (
    <div className="app">
      <Sidebar
        agents={agents}
        selectedId={selectedId}
        onSelect={setSelectedId}
        loading={loading}
        error={loadError}
      />

      <main className="main-panel">
        {selectedAgent ? (
          <ChatWindow
            key={selectedAgent.id}
            agent={selectedAgent}
            messages={messagesByAgent[selectedAgent.id] || []}
            onMessagesChange={(msgs) => handleMessagesChange(selectedAgent.id, msgs)}
          />
        ) : (
          <div className="main-empty">
            {loading ? "Loading…" : "No agent selected."}
          </div>
        )}
      </main>
    </div>
  );
}

export default function Sidebar({ agents, selectedId, onSelect, loading, error }) {
  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <span className="sidebar-title">Agents</span>
      </div>

      {loading && <div className="sidebar-status">Loading agents…</div>}
      {error && <div className="sidebar-status sidebar-status-error">{error}</div>}

      <nav className="sidebar-list">
        {agents.map((agent) => (
          <button
            key={agent.id}
            className={
              "sidebar-item" + (agent.id === selectedId ? " sidebar-item-active" : "")
            }
            onClick={() => onSelect(agent.id)}
          >
            <span className="sidebar-item-name">{agent.name}</span>
            <span className="sidebar-item-desc">{agent.description}</span>
          </button>
        ))}
      </nav>
    </aside>
  );
}

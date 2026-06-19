"""
The agent registry.

Each agent is just a config entry: an id, display info, and a "behavior"
that picks which routing logic applies. Adding a new agent to the sidebar
means adding one entry here (+ dropping PDFs in its data/{id}/docs folder
and running ingest.py) — no new routing code needed unless you want a
genuinely new behavior.

Behaviors:
    "rag_router"  -> decide_route() picks needs_docs / needs_math / general,
                     same logic as the original script version
    "general_only" -> always answers directly, no retrieval, no tools
"""
from dataclasses import dataclass


@dataclass
class AgentConfig:
    id: str
    name: str
    description: str
    behavior: str  # "rag_router" | "general_only"


AGENTS: list[AgentConfig] = [
    AgentConfig(
        id="docs-agent",
        name="Document Assistant",
        description="Answers questions from PDFs you've ingested, with math and general fallback.",
        behavior="rag_router",
    ),
    AgentConfig(
        id="general-agent",
        name="General Assistant",
        description="Plain chat, no document retrieval.",
        behavior="general_only",
    ),
]

_AGENTS_BY_ID = {a.id: a for a in AGENTS}


def get_agent(agent_id: str) -> AgentConfig | None:
    return _AGENTS_BY_ID.get(agent_id)


def list_agents() -> list[AgentConfig]:
    return AGENTS

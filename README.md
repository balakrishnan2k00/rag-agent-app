# RAG Agent App — FastAPI + React/Vite

Multi-agent chat app. Sidebar lists agents, each with its own behavior
(RAG + tools, or plain chat) and — for RAG agents — its own document set.
This is the script-based version from before, now wrapped in a real API
and a UI, so you can see what changes (and what doesn't) when you move
from a CLI tool to a served app.

```
rag-agent-app/
├── backend/          FastAPI — agent registry, routing logic, vector store
└── frontend/          React + Vite — sidebar + chat UI
```

## 1. Backend setup

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# edit .env with your Azure OpenAI key, endpoint, and deployment names
```

Add PDFs for the "Document Assistant" agent:

```bash
# drop PDFs into backend/data/docs-agent/docs/
python ingest.py docs-agent
```

Start the API:

```bash - use this only if you don't need hot reload
uvicorn main:app --port 8000
```
```bash - only if necessary use this
uvicorn main:app --reload --port 8000
```

Visit `http://localhost:8000/agents` — you should see two agents listed
as JSON. Visit `http://localhost:8000/docs` for the interactive Swagger
UI (FastAPI gives you this for free — useful for testing endpoints
without the frontend at all).

## 2. Frontend setup

In a **second terminal**:

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173`. You should see two agents in the sidebar.
Click "Document Assistant" and ask something from your PDFs — the badge
above each answer shows which route the agent took (searched documents /
used calculator / general knowledge), same as the `[agent] routed to:`
print statement from the script version.

## What's actually different from the script version

| Script version | This version |
|---|---|
| One global `store.json` | One `store.json` **per agent**, under `backend/data/{agent_id}/` |
| Single hardcoded agent | `agents.py` is a registry — add an entry, get a new sidebar item |
| `input()` loop in terminal | FastAPI `POST /agents/{id}/chat` endpoint |
| Answer printed to console | Answer + route returned as JSON, rendered as chat bubbles |
| One conversation, no concept of "switching" | Each agent keeps its own message history (in memory, per browser session) |

The core agent logic — `decide_route`, `answer_from_docs`,
`calculator_tool` — is **unchanged**. That's deliberate: the loop that
makes something "agentic" doesn't care whether it's wrapped in a CLI
script or an HTTP endpoint. Wrapping it is just plumbing.

## Adding a third agent

1. Add an entry to `AGENTS` in `backend/agents.py`:
   ```python
   AgentConfig(
       id="hr-policies",
       name="HR Policy Bot",
       description="Answers questions about company HR policy docs.",
       behavior="rag_router",
   ),
   ```
2. `mkdir -p backend/data/hr-policies/docs` and drop PDFs in
3. `python ingest.py hr-policies`
4. Restart the backend — refresh the frontend — it's in the sidebar.

No frontend changes needed; the sidebar renders whatever `/agents` returns.

## Known limitations (intentional, for a learning project)

- **No chat persistence.** Refreshing the browser clears all conversations.
  Fine for now — see the README in `backend/` for where to add SQLite or
  a JSON file if you want this later.
- **No auth.** Anyone who can reach the API can use it. Fine for
  localhost; not fine if you ever deploy this publicly without adding
  auth first.
- **No streaming.** Answers appear all at once when the request completes,
  not token-by-token. Worth adding once the rest feels solid — FastAPI
  supports `StreamingResponse` and the OpenAI SDK supports streaming
  completions; the frontend would need an `EventSource` or a fetch
  stream reader.
- **Brute-force vector search**, same as the script version — fine at
  the scale of a few hundred/thousand chunks per agent, not fine at
  enterprise scale. Azure AI Search is the natural upgrade path given
  your background.

## Troubleshooting

- **Sidebar says "Couldn't reach the backend"** — make sure `uvicorn` is
  running on port 8000 and that you started the frontend separately (two
  terminals, both running at once).
- **CORS error in browser console** — check `CORS_ORIGINS` in
  `backend/.env` matches the URL the frontend is actually running on
  (Vite defaults to `5173`, but will pick a different port if `5173` is
  taken — check your terminal output).
- **"This agent doesn't have any documents ingested yet"** — you need to
  run `python ingest.py <agent_id>` before that agent can answer
  doc-based questions.

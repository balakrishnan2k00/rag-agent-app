"""
Same brute-force cosine-similarity vector store as the script version,
but now scoped per agent: each agent gets its own data/{agent_id}/store.json
so agents never see each other's documents.
"""
import json
import os
import numpy as np

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


def _store_path(agent_id: str) -> str:
    return os.path.join(DATA_DIR, agent_id, "store.json")


def _docs_path(agent_id: str) -> str:
    return os.path.join(DATA_DIR, agent_id, "docs")


def save_store(agent_id: str, chunks: list[dict]) -> None:
    path = _store_path(agent_id)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(chunks, f)
    print(f"Saved {len(chunks)} chunks for agent '{agent_id}' to {path}")


def load_store(agent_id: str) -> list[dict]:
    path = _store_path(agent_id)
    if not os.path.exists(path):
        return []  # no docs ingested yet for this agent — not fatal
    with open(path, "r") as f:
        return json.load(f)


def cosine_similarity(a: list[float], b: list[float]) -> float:
    a, b = np.array(a), np.array(b)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def search(agent_id: str, query_embedding: list[float], k: int = 3) -> list[dict]:
    chunks = load_store(agent_id)
    if not chunks:
        return []

    scored = []
    for chunk in chunks:
        score = cosine_similarity(query_embedding, chunk["embedding"])
        scored.append({**chunk, "score": score})

    scored.sort(key=lambda c: c["score"], reverse=True)
    return scored[:k]

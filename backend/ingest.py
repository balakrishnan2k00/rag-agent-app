"""
Ingest PDFs for a specific agent.

Usage:
    python ingest.py docs-agent

Reads every PDF in data/{agent_id}/docs/, chunks + embeds them, and saves
to data/{agent_id}/store.json.
"""
import os
import sys
import glob
from pypdf import PdfReader
import tiktoken

from azure_client import embed_text
from store import save_store, _docs_path
from agents import get_agent

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

encoder = tiktoken.get_encoding("cl100k_base")


def extract_text_from_pdf(path: str) -> str:
    reader = PdfReader(path)
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages)


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    tokens = encoder.encode(text)
    chunks = []
    start = 0
    while start < len(tokens):
        end = start + chunk_size
        chunk_tokens = tokens[start:end]
        chunks.append(encoder.decode(chunk_tokens))
        start += chunk_size - overlap
    return chunks


def main():
    if len(sys.argv) != 2:
        print("Usage: python ingest.py <agent_id>")
        print("Known agent ids: docs-agent, general-agent")
        sys.exit(1)

    agent_id = sys.argv[1]
    agent = get_agent(agent_id)
    if agent is None:
        print(f"No agent with id '{agent_id}'. Check agents.py for valid ids.")
        sys.exit(1)

    docs_dir = _docs_path(agent_id)
    os.makedirs(docs_dir, exist_ok=True)

    pdf_paths = glob.glob(os.path.join(docs_dir, "*.pdf"))
    if not pdf_paths:
        print(f"No PDFs found in {docs_dir}. Drop some PDFs there and re-run.")
        return

    all_chunks = []
    chunk_id = 0

    for path in pdf_paths:
        filename = os.path.basename(path)
        print(f"Reading {filename}...")
        text = extract_text_from_pdf(path)

        if not text.strip():
            print(f"  WARNING: no extractable text in {filename}. Skipping.")
            continue

        text_chunks = chunk_text(text)
        print(f"  Split into {len(text_chunks)} chunks. Embedding...")

        for t in text_chunks:
            embedding = embed_text(t)
            all_chunks.append({
                "chunk_id": chunk_id,
                "source": filename,
                "text": t,
                "embedding": embedding,
            })
            chunk_id += 1

    if not all_chunks:
        print("Nothing was ingested. Check your PDFs.")
        return

    save_store(agent_id, all_chunks)
    print(f"\nDone. {len(all_chunks)} chunks from {len(pdf_paths)} file(s) ready for agent '{agent_id}'.")


if __name__ == "__main__":
    main()

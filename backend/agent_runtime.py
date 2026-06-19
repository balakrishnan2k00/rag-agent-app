"""
Agent runtime: given an agent config and a question, produce an answer.

This is the same decide -> act -> respond loop from the script version,
now dispatched based on the agent's `behavior` field so different sidebar
agents can have different routing logic without duplicating code.
"""
import re
from azure_client import embed_text, chat
from store import search
from agents import AgentConfig

ROUTE_OPTIONS = ["needs_docs", "needs_math", "general_knowledge"]


def decide_route(question: str) -> str:
    prompt = f"""Classify this question into exactly one category. Reply with
ONLY the category name, nothing else.

Categories:
- needs_docs: requires looking up specific information from the user's own documents
- needs_math: requires a numeric calculation
- general_knowledge: can be answered from general world knowledge, no lookup needed

Question: {question}

Category:"""
    result = chat([{"role": "user", "content": prompt}], temperature=0)
    result = result.strip().lower()

    for option in ROUTE_OPTIONS:
        if option in result:
            return option
    return "general_knowledge"


def calculator_tool(question: str) -> str:
    prompt = f"""Extract ONLY the arithmetic expression from this question,
using just numbers and + - * / ( ). No words, no units.

Question: {question}

Expression:"""
    expression = chat([{"role": "user", "content": prompt}], temperature=0).strip()

    if not re.fullmatch(r"[0-9+\-*/().\s]+", expression):
        return f"Couldn't safely extract a calculation from: {expression!r}"

    try:
        result = eval(expression)  # safe: input is regex-restricted above
        return f"{expression} = {result}"
    except Exception as e:
        return f"Calculation failed on '{expression}': {e}"


def answer_from_docs(agent_id: str, question: str, k: int = 3) -> str:
    query_embedding = embed_text(question)
    top_chunks = search(agent_id, query_embedding, k=k)

    if not top_chunks:
        return ("This agent doesn't have any documents ingested yet. "
                "Run ingest.py for this agent first.")

    if top_chunks[0]["score"] < 0.2:
        return "I couldn't find anything relevant in this agent's documents for that."

    context = "\n\n".join(
        f"[Source: {c['source']}, chunk {c['chunk_id']}, relevance {c['score']:.2f}]\n{c['text']}"
        for c in top_chunks
    )

    prompt = f"""Answer the question using ONLY the context below. If the
context doesn't contain the answer, say so plainly. Cite the source file
name for any claim you make.

Context:
{context}

Question: {question}

Answer:"""
    return chat([{"role": "user", "content": prompt}])


def answer_general(question: str) -> str:
    return chat([{"role": "user", "content": question}])


def run_agent(agent: AgentConfig, question: str) -> dict:
    """
    Returns {"answer": str, "route": str} — route is surfaced to the
    frontend so the UI can show which path the agent took, same as the
    [agent] routed to: ... print statement in the script version.
    """
    if agent.behavior == "general_only":
        return {"answer": answer_general(question), "route": "general_knowledge"}

    # default: rag_router
    route = decide_route(question)

    if route == "needs_docs":
        answer = answer_from_docs(agent.id, question)
    elif route == "needs_math":
        answer = calculator_tool(question)
    else:
        answer = answer_general(question)

    return {"answer": answer, "route": route}

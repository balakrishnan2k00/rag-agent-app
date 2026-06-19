from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from agents import get_agent
from agent_runtime import run_agent

router = APIRouter()


class ChatRequest(BaseModel):
    message: str


@router.post("/agents/{agent_id}/chat")
def chat_with_agent(agent_id: str, body: ChatRequest):
    agent = get_agent(agent_id)
    if agent is None:
        raise HTTPException(status_code=404, detail=f"No agent with id '{agent_id}'")

    if not body.message.strip():
        raise HTTPException(status_code=400, detail="message cannot be empty")

    result = run_agent(agent, body.message)
    return result  # {"answer": ..., "route": ...}

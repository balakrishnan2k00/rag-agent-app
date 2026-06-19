from fastapi import APIRouter
from agents import list_agents

router = APIRouter()


@router.get("/agents")
def get_agents():
    """Returns the agent list for the sidebar."""
    return [
        {"id": a.id, "name": a.name, "description": a.description, "behavior": a.behavior}
        for a in list_agents()
    ]

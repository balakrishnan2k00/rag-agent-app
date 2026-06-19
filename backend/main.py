"""
FastAPI app entry point.

Run with:
    uvicorn main:app --reload --port 8000
"""
import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes import agents as agents_routes
from routes import chat as chat_routes

load_dotenv()

app = FastAPI(title="RAG Agent API")

origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(agents_routes.router)
app.include_router(chat_routes.router)


@app.get("/")
def health_check():
    return {"status": "ok"}

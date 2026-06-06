import os
from typing import List

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db, list_workflows
from app.graph import agent_graph
from app.models import AgentResponse, AskRequest
from app.seed_data import seed_database

load_dotenv()

app = FastAPI(title="AI Agent Data Workflow Assistant", version="1.0.0")

origins = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    init_db()
    try:
        if not list_workflows():
            seed_database()
    except Exception:
        # Allows docs import/tests without a live DB.
        pass


@app.get("/")
def root():
    return {"message": "AI Agent Data Workflow Assistant is running"}


@app.post("/seed")
def seed():
    init_db()
    seed_database()
    return {"message": "Seed data loaded successfully"}


@app.get("/workflows", response_model=List[str])
def workflows():
    return list_workflows()


@app.post("/ask", response_model=AgentResponse)
def ask_agent(request: AskRequest):
    result = agent_graph.invoke(
        {
            "question": request.question,
            "query_type": None,
            "context": None,
            "tool_results": None,
            "agent_steps": [],
            "final_response": None,
        }
    )
    return result["final_response"]

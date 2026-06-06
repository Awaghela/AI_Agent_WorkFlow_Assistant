from typing import Any, List, Optional
from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(..., min_length=3, description="Natural language workflow question")


class AgentStep(BaseModel):
    name: str
    detail: str


class AgentResponse(BaseModel):
    answer: str
    query_type: str
    root_cause: Optional[str] = None
    affected_workflows: List[str] = Field(default_factory=list)
    recommended_fix: Optional[str] = None
    confidence: float = Field(default=0.75, ge=0, le=1)
    sources: List[str] = Field(default_factory=list)
    agent_steps: List[AgentStep] = Field(default_factory=list)
    raw_context: Optional[str] = None


class WorkflowDocument(BaseModel):
    title: str
    content: str
    doc_type: str


class WorkflowDependency(BaseModel):
    workflow_name: str
    upstream_name: str

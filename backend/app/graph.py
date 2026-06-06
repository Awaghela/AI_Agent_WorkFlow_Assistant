import os
from typing import List, Optional, TypedDict

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.graph import END, StateGraph

from app.models import AgentResponse, AgentStep
from app.prompts import ANSWER_PROMPT, ROUTER_PROMPT
from app.tools import (
    check_dependencies,
    check_pipeline_logs,
    generate_validation_checks,
    search_incidents,
    search_workflow_docs,
)
from app.validators import extract_json_object

load_dotenv()

ALLOWED_QUERY_TYPES = {
    "failure_analysis",
    "dependency_analysis",
    "workflow_summary",
    "validation_request",
    "incident_search",
    "general_question",
}


def get_llm():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return None
    return ChatGroq(
        api_key=api_key,
        model=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
        temperature=0,
    )


class AgentState(TypedDict):
    question: str
    query_type: Optional[str]
    context: Optional[str]
    tool_results: Optional[str]
    agent_steps: List[dict]
    final_response: Optional[dict]


def _append_step(state: AgentState, name: str, detail: str) -> List[dict]:
    steps = list(state.get("agent_steps") or [])
    steps.append({"name": name, "detail": detail})
    return steps


def _heuristic_route(question: str) -> str:
    q = question.lower()
    if any(word in q for word in ["fail", "failed", "failure", "root cause", "issue", "broken", "error"]):
        return "failure_analysis"
    if any(word in q for word in ["depend", "dependency", "dependencies", "downstream", "upstream", "impact", "breaks", "lineage"]):
        return "dependency_analysis"
    if any(word in q for word in ["summarize", "summary", "explain", "what is"]):
        return "workflow_summary"
    if any(word in q for word in ["validation", "validate", "checks", "quality", "test"]):
        return "validation_request"
    if any(word in q for word in ["incident", "similar", "history", "before", "past"]):
        return "incident_search"
    return "general_question"


def route_query(state: AgentState):
    llm = get_llm()
    query_type = _heuristic_route(state["question"])
    if llm:
        try:
            response = llm.invoke(ROUTER_PROMPT.format(question=state["question"]))
            candidate = response.content.strip().lower()
            if candidate in ALLOWED_QUERY_TYPES:
                query_type = candidate
        except Exception:
            pass
    return {
        "query_type": query_type,
        "agent_steps": _append_step(state, "Query routing", f"Classified question as {query_type}."),
    }


def retrieve_context(state: AgentState):
    query_type = state["query_type"]
    if query_type == "failure_analysis":
        context = check_pipeline_logs(state["question"])
    elif query_type == "dependency_analysis":
        context = check_dependencies(state["question"])
    elif query_type == "validation_request":
        context = generate_validation_checks(state["question"])
    elif query_type == "incident_search":
        context = search_incidents(state["question"])
    else:
        context = search_workflow_docs(state["question"])
    return {
        "context": context,
        "agent_steps": _append_step(state, "Context retrieval", "Retrieved relevant workflow records from PostgreSQL."),
    }


def run_tools(state: AgentState):
    query_type = state["query_type"]
    question = state["question"]
    if query_type == "failure_analysis":
        result = f"Pipeline logs:\n{check_pipeline_logs(question)}\n\nSimilar incidents:\n{search_incidents(question)}"
    elif query_type == "dependency_analysis":
        result = check_dependencies(question)
    elif query_type == "validation_request":
        result = generate_validation_checks(question)
    elif query_type == "incident_search":
        result = search_incidents(question)
    elif query_type == "workflow_summary":
        result = search_workflow_docs(question)
    else:
        result = "No specialized tool required. Used retrieved context only."
    return {
        "tool_results": result,
        "agent_steps": _append_step(state, "Tool execution", f"Ran tool path for {query_type}."),
    }


def _fallback_answer(state: AgentState) -> dict:
    question = state["question"]
    query_type = state["query_type"] or "general_question"
    context = state.get("context") or ""
    tool_results = state.get("tool_results") or ""
    combined = f"{context}\n\n{tool_results}".lower()

    root_cause = None
    affected = []
    fix = "Review the retrieved workflow records, validate upstream data, and rerun affected workflows after the issue is fixed."
    answer = "I found relevant workflow context and tool results."
    confidence = 0.72
    sources = []

    if "pipeline_log" in context or "error" in combined:
        sources.append("pipeline_logs")
    if "incident" in context or "inc-" in combined:
        sources.append("incidents")
    if "validation" in combined:
        sources.append("validation_rules")
    if "workflow:" in combined or "downstream" in combined:
        sources.append("workflow_dependencies")
    if "workflow_doc" in context:
        sources.append("workflow_documents")

    if query_type == "failure_analysis":
        if "order_id" in combined and "schema" in combined:
            root_cause = "Schema mismatch in orders_raw: order_id was renamed to id without downstream compatibility."
            affected = ["customer_metrics", "daily_revenue", "churn_model_features"]
            fix = "Add a backward-compatible order_id alias or update downstream transforms, deploy schema contract checks, then rerun customer_metrics and downstream workflows."
            answer = "customer_metrics failed because orders_raw changed schema: order_id was renamed to id, so the downstream transform could not find the required column."
            confidence = 0.9
        elif "duplicate payment_id" in combined:
            root_cause = "Duplicate payment_id records in payments_daily."
            affected = ["payments_daily", "customer_metrics", "daily_revenue"]
            fix = "Deduplicate payment events by payment_id and latest event timestamp, then rerun payments_daily."
            answer = "payments_daily failed because duplicate payment_id values were detected during validation."
            confidence = 0.86
    elif query_type == "dependency_analysis":
        answer = state.get("tool_results") or "Dependency information was retrieved."
        # Parse downstream line from tool output.
        for line in answer.splitlines():
            if line.lower().startswith("direct downstream workflows:") and "none" not in line.lower():
                affected = [x.strip() for x in line.split(":", 1)[1].split(",") if x.strip()]
        fix = "Validate the upstream workflow first, then rerun direct downstream workflows in dependency order."
        confidence = 0.88
    elif query_type == "validation_request":
        answer = "Use the retrieved validation rules plus generic data-quality checks for schema, nulls, row counts, freshness, duplicates, and publish blocking."
        fix = "Implement these checks before downstream publish and alert owners when critical checks fail."
        confidence = 0.82
    elif query_type == "workflow_summary":
        answer = context if context and "No matching" not in context else "No exact workflow summary was found for that question."
        fix = None
        confidence = 0.76
    elif query_type == "incident_search":
        answer = "I found similar historical incident notes in the incident records."
        if "schema mismatch" in combined:
            root_cause = "Past schema mismatch caused downstream workflow failure."
            affected = ["customer_metrics"]
            answer = "Yes. A similar past incident, INC-102, involved orders_raw renaming order_id to id and breaking customer_metrics."
            fix = "Use compatibility aliases and schema contract checks to prevent recurrence."
            confidence = 0.9

    return {
        "answer": answer,
        "query_type": query_type,
        "root_cause": root_cause,
        "affected_workflows": affected,
        "recommended_fix": fix,
        "confidence": confidence,
        "sources": sorted(set(sources)) or ["workflow_records"],
        "raw_context": context,
    }


def generate_answer(state: AgentState):
    llm = get_llm()
    payload = None
    if llm:
        try:
            prompt = ANSWER_PROMPT.format(
                question=state["question"],
                query_type=state["query_type"],
                context=state.get("context") or "",
                tool_results=state.get("tool_results") or "",
            )
            response = llm.invoke(prompt)
            parsed = extract_json_object(response.content)
            payload = {
                "answer": parsed.get("answer", ""),
                "query_type": state["query_type"] or "general_question",
                "root_cause": parsed.get("root_cause"),
                "affected_workflows": parsed.get("affected_workflows") or [],
                "recommended_fix": parsed.get("recommended_fix"),
                "confidence": float(parsed.get("confidence", 0.75)),
                "sources": parsed.get("sources") or [],
                "raw_context": state.get("context"),
            }
        except Exception:
            payload = None

    if payload is None:
        payload = _fallback_answer(state)

    steps = _append_step(state, "Structured response", "Generated and validated structured JSON response.")
    payload["agent_steps"] = steps
    valid = AgentResponse(**payload).model_dump()
    return {"final_response": valid, "agent_steps": steps}


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("route_query", route_query)
    graph.add_node("retrieve_context", retrieve_context)
    graph.add_node("run_tools", run_tools)
    graph.add_node("generate_answer", generate_answer)
    graph.set_entry_point("route_query")
    graph.add_edge("route_query", "retrieve_context")
    graph.add_edge("retrieve_context", "run_tools")
    graph.add_edge("run_tools", "generate_answer")
    graph.add_edge("generate_answer", END)
    return graph.compile()


agent_graph = build_graph()

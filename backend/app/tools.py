import re
from typing import Dict, List

from app.database import get_downstream, get_upstream, list_workflows, search_documents


def _extract_workflow_name(question: str) -> str | None:
    workflows = list_workflows()
    question_lower = question.lower()
    for workflow in sorted(workflows, key=len, reverse=True):
        if workflow.lower() in question_lower:
            return workflow
    snake_candidates = re.findall(r"[a-zA-Z]+(?:_[a-zA-Z]+)+", question)
    return snake_candidates[0] if snake_candidates else None


def format_docs(docs: List[Dict[str, str]]) -> str:
    if not docs:
        return "No matching records found."
    return "\n\n".join(
        f"Source: {doc['doc_type']} | Title: {doc['title']}\n{doc['content']}"
        for doc in docs
    )


def search_workflow_docs(question: str) -> str:
    workflow = _extract_workflow_name(question) or question
    docs = search_documents(workflow, doc_type="workflow_doc", limit=5)
    return format_docs(docs)


def check_pipeline_logs(question: str) -> str:
    workflow = _extract_workflow_name(question) or question
    docs = search_documents(workflow, doc_type="pipeline_log", limit=6)
    return format_docs(docs)


def search_incidents(question: str) -> str:
    docs = search_documents(question, doc_type="incident", limit=6)
    if not docs:
        workflow = _extract_workflow_name(question)
        docs = search_documents(workflow or "schema mismatch duplicate stale", doc_type="incident", limit=6)
    return format_docs(docs)


def check_dependencies(question: str) -> str:
    workflow = _extract_workflow_name(question)
    if not workflow:
        return "No workflow name found in the dependency question."
    downstream = get_downstream(workflow)
    upstream = get_upstream(workflow)
    lines = [f"Workflow: {workflow}"]
    lines.append(f"Upstream dependencies: {', '.join(upstream) if upstream else 'None found'}")
    lines.append(f"Direct downstream workflows: {', '.join(downstream) if downstream else 'None found'}")
    return "\n".join(lines)


def generate_validation_checks(question: str) -> str:
    workflow = _extract_workflow_name(question) or question
    docs = search_documents(workflow, doc_type="validation_rule", limit=5)
    base = format_docs(docs)
    generic = """
Recommended generic checks:
1. Validate required columns and schema compatibility.
2. Check nulls in primary keys and business-critical fields.
3. Compare row count against previous successful run.
4. Verify upstream freshness before publishing outputs.
5. Check duplicate IDs before aggregation.
6. Block downstream publish when critical validations fail.
""".strip()
    return f"{base}\n\n{generic}"

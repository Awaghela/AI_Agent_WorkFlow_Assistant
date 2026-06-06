from app.graph import _heuristic_route
from app.models import AgentResponse


def test_router_failure():
    assert _heuristic_route("Why did customer_metrics fail?") == "failure_analysis"


def test_router_dependency():
    assert _heuristic_route("What depends on orders_raw?") == "dependency_analysis"


def test_response_schema():
    response = AgentResponse(
        answer="Test",
        query_type="failure_analysis",
        confidence=0.8,
    )
    assert response.answer == "Test"
    assert response.affected_workflows == []

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.modules.dsa.dag import DagCycleError, topological_sort, validate_dag_edges
from app.modules.dsa.seed import CURRICULUM_SEED, validate_seed_dag


def test_curriculum_seed_covers_all_15_stages_and_valid_dag() -> None:
    assert len(CURRICULUM_SEED) == 15
    stage_numbers = [cat.stage_number for cat in CURRICULUM_SEED]
    assert stage_numbers == list(range(1, 16))
    # Raises DagCycleError if any seeded prerequisite edge introduces a cycle
    validate_seed_dag()


def test_dag_rejects_self_loop_and_cycle() -> None:
    with pytest.raises(DagCycleError):
        validate_dag_edges([("arrays", "arrays")])

    with pytest.raises(DagCycleError):
        validate_dag_edges([("a", "b"), ("b", "c"), ("c", "a")])


def test_topological_sort_orders_prerequisites_first() -> None:
    order = topological_sort(
        ["arrays", "two-pointers", "sliding-window"],
        [("arrays", "two-pointers"), ("two-pointers", "sliding-window")],
    )
    assert order == ["arrays", "two-pointers", "sliding-window"]


def test_dsa_endpoints_require_authentication() -> None:
    client = TestClient(app)
    assert client.get("/api/v1/dsa/categories").status_code == 401
    assert client.get("/api/v1/dsa/topics").status_code == 401
    assert client.get("/api/v1/dsa/roadmap").status_code == 401
    assert client.post("/api/v1/admin/dsa/seed").status_code == 401

import pytest
from app.services.eval_set_manager import EvalSetManager


def test_create_eval_set(db_session):
    manager = EvalSetManager(db_session)
    eval_set = manager.create_eval_set(
        name="Code Generation",
        category="coding",
        description="Test code generation capabilities"
    )
    assert eval_set.name == "Code Generation"
    assert eval_set.category == "coding"


def test_list_eval_sets(db_session):
    manager = EvalSetManager(db_session)
    manager.create_eval_set(name="Set 1", category="coding")
    manager.create_eval_set(name="Set 2", category="coding")
    manager.create_eval_set(name="Set 3", category="writing")

    all_sets = manager.list_eval_sets()
    assert len(all_sets) == 3

    coding_sets = manager.list_eval_sets(category="coding")
    assert len(coding_sets) == 2


def test_add_case(db_session):
    manager = EvalSetManager(db_session)
    eval_set = manager.create_eval_set(name="Test Set", category="test")

    case = manager.add_case(
        eval_set_id=eval_set.id,
        prompt="Write a hello world program",
        expected_output='print("Hello, World!")',
        tags=["python", "basic"]
    )
    assert case.prompt == "Write a hello world program"
    assert case.tags == ["python", "basic"]


def test_get_cases(db_session):
    manager = EvalSetManager(db_session)
    eval_set = manager.create_eval_set(name="Test Set", category="test")

    manager.add_case(eval_set_id=eval_set.id, prompt="Case 1")
    manager.add_case(eval_set_id=eval_set.id, prompt="Case 2")
    manager.add_case(eval_set_id=eval_set.id, prompt="Case 3")

    cases = manager.get_cases(eval_set.id)
    assert len(cases) == 3


def test_delete_case(db_session):
    manager = EvalSetManager(db_session)
    eval_set = manager.create_eval_set(name="Test Set", category="test")
    case = manager.add_case(eval_set_id=eval_set.id, prompt="To delete")

    manager.delete_case(case.id)
    assert manager.get_case(case.id) is None


def test_create_eval_set_api(client):
    response = client.post("/api/eval-sets", json={
        "name": "Code Generation",
        "category": "coding",
        "description": "Test code generation"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Code Generation"


def test_list_eval_sets_api(client):
    client.post("/api/eval-sets", json={
        "name": "Set 1",
        "category": "coding"
    })
    response = client.get("/api/eval-sets")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1


def test_add_case_api(client):
    create_response = client.post("/api/eval-sets", json={
        "name": "Test Set",
        "category": "test"
    })
    eval_set_id = create_response.json()["id"]

    response = client.post(f"/api/eval-sets/{eval_set_id}/cases", json={
        "prompt": "Write a hello world program",
        "expected_output": 'print("Hello, World!")',
        "tags": ["python"]
    })
    assert response.status_code == 200
    data = response.json()
    assert data["prompt"] == "Write a hello world program"


def test_get_cases_api(client):
    create_response = client.post("/api/eval-sets", json={
        "name": "Test Set",
        "category": "test"
    })
    eval_set_id = create_response.json()["id"]

    client.post(f"/api/eval-sets/{eval_set_id}/cases", json={"prompt": "Case 1"})
    client.post(f"/api/eval-sets/{eval_set_id}/cases", json={"prompt": "Case 2"})

    response = client.get(f"/api/eval-sets/{eval_set_id}/cases")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2

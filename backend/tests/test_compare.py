import pytest
from unittest.mock import AsyncMock, patch
from app.services.compare_engine import CompareEngine, CompareResultResponse
from app.services.provider_manager import ProviderManager, ProviderConfig
from app.services.eval_set_manager import EvalSetManager


@pytest.fixture
def setup_data(db_session):
    provider_manager = ProviderManager(db_session)
    provider = provider_manager.add_provider(ProviderConfig(
        name="OpenAI",
        sdk_type="openai",
        base_url="https://api.openai.com/v1",
        api_key="test-key",
        models=["gpt-4"]
    ))

    eval_manager = EvalSetManager(db_session)
    eval_set = eval_manager.create_eval_set(name="Test", category="test")
    case = eval_manager.add_case(
        eval_set_id=eval_set.id,
        prompt="What is 2+2?"
    )

    return {
        "provider_id": provider.id,
        "case": case
    }


@pytest.fixture
def api_setup_data(client):
    """API 测试专用 fixture，通过 API 创建测试数据"""
    provider_resp = client.post("/api/providers", json={
        "name": "OpenAI",
        "sdk_type": "openai",
        "base_url": "https://api.openai.com/v1",
        "api_key": "test-key",
        "models": ["gpt-4"]
    })
    provider = provider_resp.json()

    eval_set_resp = client.post("/api/eval-sets", json={
        "name": "Test",
        "category": "test"
    })
    eval_set = eval_set_resp.json()

    case_resp = client.post(f"/api/eval-sets/{eval_set['id']}/cases", json={
        "prompt": "What is 2+2?"
    })
    case = case_resp.json()

    return {
        "provider_id": provider["id"],
        "case": case
    }


@pytest.mark.asyncio
async def test_run_compare(db_session, setup_data):
    engine = CompareEngine(db_session)

    with patch.object(engine, '_call_model') as mock_call:
        mock_call.return_value = AsyncMock(
            case_id="",
            provider_id=setup_data["provider_id"],
            model="gpt-4",
            response="4",
            latency_ms=100,
            token_usage={"input_tokens": 10, "output_tokens": 5}
        )

        results = await engine.run_compare(
            case=setup_data["case"],
            providers=[(setup_data["provider_id"], "gpt-4")]
        )

        assert len(results) == 1
        assert results[0].response == "4"


def test_run_compare_api(client, api_setup_data):
    mock_result = CompareResultResponse(
        case_id="",
        provider_id=api_setup_data["provider_id"],
        model="gpt-4",
        response="4",
        latency_ms=100,
        token_usage={"input_tokens": 10, "output_tokens": 5}
    )

    with patch("app.routers.compare.CompareEngine.run_compare", new_callable=AsyncMock) as mock_run:
        mock_run.return_value = [mock_result]

        response = client.post("/api/compare", json={
            "case_id": api_setup_data["case"]["id"],
            "providers": [[api_setup_data["provider_id"], "gpt-4"]]
        })
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["response"] == "4"


def test_run_compare_api_not_found(client):
    response = client.post("/api/compare", json={
        "case_id": "nonexistent",
        "providers": [["fake-provider", "gpt-4"]]
    })
    assert response.status_code == 404


def test_get_results_api(client, api_setup_data):
    response = client.get(f"/api/compare/results/{api_setup_data['case']['id']}")
    assert response.status_code == 200


def test_run_batch_compare_api(client, api_setup_data):
    mock_result = CompareResultResponse(
        case_id="",
        provider_id=api_setup_data["provider_id"],
        model="gpt-4",
        response="4",
        latency_ms=100,
        token_usage={"input_tokens": 10, "output_tokens": 5}
    )

    with patch("app.routers.compare.CompareEngine.run_batch_compare", new_callable=AsyncMock) as mock_run:
        mock_run.return_value = {api_setup_data["case"]["id"]: [mock_result]}

        response = client.post("/api/compare/batch", json={
            "case_ids": [api_setup_data["case"]["id"]],
            "providers": [[api_setup_data["provider_id"], "gpt-4"]]
        })
        assert response.status_code == 200
        data = response.json()
        assert api_setup_data["case"]["id"] in data

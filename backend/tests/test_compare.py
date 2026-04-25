import pytest
from unittest.mock import AsyncMock, patch
from app.services.compare_engine import CompareEngine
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

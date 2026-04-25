import pytest
from unittest.mock import AsyncMock, patch
from langchain_core.messages import AIMessage
from app.services.agent_engine import AgentEngine
from app.services.provider_manager import ProviderManager, ProviderConfig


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
    return {
        "provider_id": provider.id,
        "provider_manager": provider_manager
    }


@pytest.mark.asyncio
async def test_chat(db_session, setup_data):
    engine = AgentEngine(setup_data["provider_manager"])

    with patch.object(engine, '_create_agent') as mock_create:
        mock_agent = AsyncMock()
        mock_agent.ainvoke.return_value = {
            "messages": [AIMessage(content="Hello!")]
        }
        mock_create.return_value = mock_agent

        response = await engine.chat(
            provider_id=setup_data["provider_id"],
            model="gpt-4",
            message="Hi"
        )
        assert response == "Hello!"


@pytest.mark.asyncio
async def test_chain_call(db_session, setup_data):
    engine = AgentEngine(setup_data["provider_manager"])

    with patch.object(engine, '_create_agent') as mock_create:
        mock_agent1 = AsyncMock()
        mock_agent1.ainvoke.return_value = {
            "messages": [AIMessage(content="Step 1 result")]
        }

        mock_agent2 = AsyncMock()
        mock_agent2.ainvoke.return_value = {
            "messages": [AIMessage(content="Final result")]
        }

        mock_create.side_effect = [mock_agent1, mock_agent2]

        response = await engine.chain_call(
            agents=[
                (setup_data["provider_id"], "gpt-4"),
                (setup_data["provider_id"], "gpt-4")
            ],
            message="Start"
        )
        assert response == "Final result"


def test_chat_api(client, setup_data):
    with patch("app.services.agent_engine.AgentEngine.chat") as mock_chat:
        mock_chat.return_value = "Hello!"

        response = client.post("/api/agent/chat", json={
            "provider_id": setup_data["provider_id"],
            "model": "gpt-4",
            "message": "Hi"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["response"] == "Hello!"


def test_chain_api(client, setup_data):
    with patch("app.services.agent_engine.AgentEngine.chain_call") as mock_chain:
        mock_chain.return_value = "Final result"

        response = client.post("/api/agent/chain", json={
            "agents": [[setup_data["provider_id"], "gpt-4"]],
            "message": "Start"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["response"] == "Final result"

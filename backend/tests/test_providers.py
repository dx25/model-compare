import pytest
from app.services.provider_manager import ProviderManager, ProviderConfig


def test_add_provider(db_session):
    manager = ProviderManager(db_session)
    config = ProviderConfig(
        name="OpenAI",
        sdk_type="openai",
        base_url="https://api.openai.com/v1",
        api_key="test-key",
        models=["gpt-4", "gpt-3.5-turbo"]
    )
    provider = manager.add_provider(config)
    assert provider.name == "OpenAI"
    assert provider.sdk_type == "openai"
    assert provider.id is not None


def test_list_providers(db_session):
    manager = ProviderManager(db_session)
    config1 = ProviderConfig(
        name="OpenAI",
        sdk_type="openai",
        base_url="https://api.openai.com/v1",
        api_key="key1",
        models=["gpt-4"]
    )
    config2 = ProviderConfig(
        name="Anthropic",
        sdk_type="anthropic",
        base_url="https://api.anthropic.com",
        api_key="key2",
        models=["claude-3"]
    )
    manager.add_provider(config1)
    manager.add_provider(config2)
    providers = manager.list_providers()
    assert len(providers) == 2


def test_remove_provider(db_session):
    manager = ProviderManager(db_session)
    config = ProviderConfig(
        name="OpenAI",
        sdk_type="openai",
        base_url="https://api.openai.com/v1",
        api_key="test-key",
        models=["gpt-4"]
    )
    provider = manager.add_provider(config)
    manager.remove_provider(provider.id)
    assert manager.get_provider(provider.id) is None


def test_update_provider(db_session):
    manager = ProviderManager(db_session)
    config = ProviderConfig(
        name="OpenAI",
        sdk_type="openai",
        base_url="https://api.openai.com/v1",
        api_key="old-key",
        models=["gpt-4"]
    )
    provider = manager.add_provider(config)

    new_config = ProviderConfig(
        name="OpenAI Updated",
        sdk_type="openai",
        base_url="https://api.openai.com/v1",
        api_key="new-key",
        models=["gpt-4", "gpt-4-turbo"]
    )
    updated = manager.update_provider(provider.id, new_config)
    assert updated.name == "OpenAI Updated"
    assert updated.api_key == "new-key"


# ── API 测试 ──────────────────────────────────────────────

def test_create_provider_api(client):
    response = client.post("/api/providers", json={
        "name": "OpenAI",
        "sdk_type": "openai",
        "base_url": "https://api.openai.com/v1",
        "api_key": "test-key",
        "models": ["gpt-4"]
    })
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "OpenAI"
    assert "id" in data


def test_list_providers_api(client):
    client.post("/api/providers", json={
        "name": "OpenAI",
        "sdk_type": "openai",
        "base_url": "https://api.openai.com/v1",
        "api_key": "key1",
        "models": ["gpt-4"]
    })
    response = client.get("/api/providers")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1


def test_delete_provider_api(client):
    create_response = client.post("/api/providers", json={
        "name": "OpenAI",
        "sdk_type": "openai",
        "base_url": "https://api.openai.com/v1",
        "api_key": "test-key",
        "models": ["gpt-4"]
    })
    provider_id = create_response.json()["id"]

    delete_response = client.delete(f"/api/providers/{provider_id}")
    assert delete_response.status_code == 200

    get_response = client.get(f"/api/providers/{provider_id}")
    assert get_response.status_code == 404


def test_get_provider_api(client):
    # Create a provider first
    create_response = client.post("/api/providers", json={
        "name": "OpenAI",
        "sdk_type": "openai",
        "base_url": "https://api.openai.com/v1",
        "api_key": "test-key",
        "models": ["gpt-4"]
    })
    provider_id = create_response.json()["id"]

    # Get single provider
    response = client.get(f"/api/providers/{provider_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "OpenAI"


def test_get_provider_not_found_api(client):
    response = client.get("/api/providers/nonexistent-id")
    assert response.status_code == 404


def test_update_provider_api(client):
    # Create a provider first
    create_response = client.post("/api/providers", json={
        "name": "OpenAI",
        "sdk_type": "openai",
        "base_url": "https://api.openai.com/v1",
        "api_key": "old-key",
        "models": ["gpt-4"]
    })
    provider_id = create_response.json()["id"]

    # Update provider
    response = client.put(f"/api/providers/{provider_id}", json={
        "name": "OpenAI Updated",
        "sdk_type": "openai",
        "base_url": "https://api.openai.com/v1",
        "api_key": "new-key",
        "models": ["gpt-4", "gpt-4-turbo"]
    })
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "OpenAI Updated"
    assert data["api_key"] == "new-key"

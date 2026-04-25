import pytest
from app.services.provider_manager import ProviderManager, ProviderConfig


def test_add_provider(client, db_session):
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


def test_list_providers(client, db_session):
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


def test_remove_provider(client, db_session):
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


def test_update_provider(client, db_session):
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

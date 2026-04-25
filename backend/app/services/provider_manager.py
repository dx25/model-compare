import uuid
from typing import Literal
from pydantic import BaseModel
from sqlalchemy.orm import Session
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from app.models.provider import Provider


class ProviderConfig(BaseModel):
    name: str
    sdk_type: Literal["openai", "anthropic"]
    base_url: str
    api_key: str
    models: list[str] = []


class ProviderManager:
    def __init__(self, db: Session):
        self.db = db

    def add_provider(self, config: ProviderConfig) -> Provider:
        provider = Provider(
            id=str(uuid.uuid4()),
            name=config.name,
            sdk_type=config.sdk_type,
            base_url=config.base_url,
            api_key=config.api_key,
            models=config.models
        )
        self.db.add(provider)
        self.db.commit()
        self.db.refresh(provider)
        return provider

    def remove_provider(self, provider_id: str) -> None:
        provider = self.db.query(Provider).filter(Provider.id == provider_id).first()
        if provider:
            self.db.delete(provider)
            self.db.commit()

    def list_providers(self) -> list[Provider]:
        return self.db.query(Provider).all()

    def get_provider(self, provider_id: str) -> Provider | None:
        return self.db.query(Provider).filter(Provider.id == provider_id).first()

    def update_provider(self, provider_id: str, config: ProviderConfig) -> Provider | None:
        provider = self.get_provider(provider_id)
        if provider:
            provider.name = config.name
            provider.sdk_type = config.sdk_type
            provider.base_url = config.base_url
            provider.api_key = config.api_key
            provider.models = config.models
            self.db.commit()
            self.db.refresh(provider)
        return provider

    def get_llm(self, provider_id: str, model: str):
        provider = self.get_provider(provider_id)
        if not provider:
            raise ValueError(f"Provider {provider_id} not found")

        if provider.sdk_type == "openai":
            return ChatOpenAI(
                model=model,
                openai_api_key=provider.api_key,
                openai_api_base=provider.base_url
            )
        elif provider.sdk_type == "anthropic":
            return ChatAnthropic(
                model=model,
                anthropic_api_key=provider.api_key,
                base_url=provider.base_url
            )
        else:
            raise ValueError(f"Unknown SDK type: {provider.sdk_type}")

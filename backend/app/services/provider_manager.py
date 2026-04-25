import uuid
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy.orm import Session
from openai import AsyncOpenAI
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_anthropic import ChatAnthropic
from app.models.provider import Provider


class OpenAICompatibleChat(BaseChatModel):
    """OpenAI 兼容的 Chat 模型，确保发送 max_tokens 而非 max_completion_tokens"""

    model: str
    api_key: str
    base_url: str
    max_tokens: int = 4096

    model_config = ConfigDict(arbitrary_types_allowed=True)

    @property
    def _llm_type(self):
        return "openai-compatible"

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        raise NotImplementedError("Use _agenerate instead")

    async def _agenerate(self, messages, stop=None, run_manager=None, **kwargs):
        client = AsyncOpenAI(api_key=self.api_key, base_url=self.base_url)

        openai_messages = []
        for msg in messages:
            if isinstance(msg, HumanMessage):
                openai_messages.append({"role": "user", "content": msg.content})
            elif isinstance(msg, AIMessage):
                openai_messages.append({"role": "assistant", "content": msg.content})
            elif isinstance(msg, SystemMessage):
                openai_messages.append({"role": "system", "content": msg.content})
            else:
                openai_messages.append({"role": "user", "content": str(msg)})

        resp = await client.chat.completions.create(
            model=self.model,
            messages=openai_messages,
            max_tokens=self.max_tokens,
            stop=stop
        )

        usage = resp.usage
        message = AIMessage(
            content=resp.choices[0].message.content,
            usage_metadata={
                "input_tokens": usage.prompt_tokens if usage else 0,
                "output_tokens": usage.completion_tokens if usage else 0,
                "total_tokens": usage.total_tokens if usage else 0
            }
        )
        return ChatResult(generations=[ChatGeneration(message=message)])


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
            return OpenAICompatibleChat(
                model=model,
                api_key=provider.api_key,
                base_url=provider.base_url,
                max_tokens=4096
            )
        elif provider.sdk_type == "anthropic":
            return ChatAnthropic(
                model=model,
                anthropic_api_key=provider.api_key,
                base_url=provider.base_url
            )
        else:
            raise ValueError(f"Unknown SDK type: {provider.sdk_type}")

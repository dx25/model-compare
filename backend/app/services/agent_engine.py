from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, AIMessage
from app.tools import (
    CodeExecutionTool,
    WebSearchTool,
    FileOperationTool,
    DatabaseQueryTool
)
from app.services.provider_manager import ProviderManager


class AgentEngine:
    def __init__(self, provider_manager: ProviderManager):
        self.provider_manager = provider_manager
        self.tools = self._init_tools()

    def _init_tools(self):
        return [
            CodeExecutionTool(),
            WebSearchTool(),
            FileOperationTool(),
            DatabaseQueryTool()
        ]

    def _create_agent(self, provider_id: str, model: str):
        llm = self.provider_manager.get_llm(provider_id, model)
        agent = create_agent(
            llm,
            tools=self.tools,
            system_prompt="You are a helpful assistant with access to tools."
        )
        return agent

    def _extract_response(self, result: dict) -> str:
        messages = result.get("messages", [])
        for msg in reversed(messages):
            if isinstance(msg, AIMessage) and msg.content:
                return msg.content
        return ""

    async def chat(
        self,
        provider_id: str,
        model: str,
        message: str,
        history: list[dict] = []
    ) -> str:
        agent = self._create_agent(provider_id, model)
        messages = []
        for h in history:
            if h.get("role") == "user":
                messages.append(HumanMessage(content=h["content"]))
            elif h.get("role") == "assistant":
                messages.append(AIMessage(content=h["content"]))
        messages.append(HumanMessage(content=message))
        result = await agent.ainvoke({"messages": messages})
        return self._extract_response(result)

    async def chain_call(
        self,
        agents: list[tuple[str, str]],
        message: str
    ) -> str:
        current_message = message
        for provider_id, model in agents:
            agent = self._create_agent(provider_id, model)
            result = await agent.ainvoke({
                "messages": [HumanMessage(content=current_message)]
            })
            current_message = self._extract_response(result)
        return current_message

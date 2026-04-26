from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.tools import BaseTool
from app.tools import (
    CodeExecutionTool,
    WebSearchTool,
    FileOperationTool,
    DatabaseQueryTool
)
from app.services.provider_manager import ProviderManager
from app.services.mcp_manager import MCPClientManager


class AgentEngine:
    def __init__(self, provider_manager: ProviderManager, mcp_manager: MCPClientManager | None = None):
        self.provider_manager = provider_manager
        self.mcp_manager = mcp_manager
        self.tools = self._init_tools()

    def _init_tools(self) -> list[BaseTool]:
        """初始化工具列表：内置工具 + MCP 工具"""
        tools: list[BaseTool] = [
            CodeExecutionTool(),
            WebSearchTool(),
            FileOperationTool(),
            DatabaseQueryTool()
        ]
        if self.mcp_manager:
            mcp_tools = self.mcp_manager.get_all_tools()
            if mcp_tools:
                tools.extend(mcp_tools)
        return tools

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

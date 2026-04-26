import json
import logging
from pathlib import Path
from langchain_core.tools import BaseTool
from langchain_mcp_adapters.tools import load_mcp_tools

logger = logging.getLogger(__name__)


class MCPClientManager:
    """管理 MCP Server 连接和工具发现"""

    def __init__(self, config_path: str = "mcp_servers.json"):
        self.config_path = config_path
        self._all_tools: list[BaseTool] = []

    async def initialize(self):
        """读取配置并加载所有 MCP Server 的工具"""
        config = self._load_config()
        mcp_servers = config.get("mcpServers", {})

        for name, server_config in mcp_servers.items():
            try:
                await self._load_server_tools(name, server_config)
            except Exception as e:
                logger.warning(f"Failed to load MCP server '{name}': {e}")

    def _load_config(self) -> dict:
        """读取 mcp_servers.json 配置文件"""
        config_file = Path(self.config_path)
        if not config_file.exists():
            logger.info(f"MCP config not found: {self.config_path}, skipping")
            return {}
        try:
            with open(config_file) as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            logger.error(f"Invalid MCP config: {e}")
            return {}

    async def _load_server_tools(self, name: str, config: dict):
        """加载单个 MCP Server 的工具"""
        transport = config.get("transport", "stdio")

        if transport == "stdio":
            connection = {
                "transport": "stdio",
                "command": config["command"],
                "args": config.get("args", []),
            }
            if "env" in config:
                connection["env"] = config["env"]
        elif transport == "sse":
            connection = {
                "transport": "sse",
                "url": config["url"],
            }
        else:
            logger.warning(f"Unknown transport '{transport}' for MCP server '{name}'")
            return

        tools = await load_mcp_tools(
            None,
            connection=connection,
            server_name=name,
            tool_name_prefix=True,
        )
        self._all_tools.extend(tools)
        logger.info(f"MCP server '{name}': loaded {len(tools)} tools")

    def get_all_tools(self) -> list[BaseTool]:
        """返回所有 MCP 工具"""
        return self._all_tools

    async def close(self):
        """清理资源"""
        self._all_tools.clear()

# MCP 支持设计

## 概述

为 Agent 引擎添加 MCP (Model Context Protocol) 支持，使 Agent 能够连接外部 MCP Server 并使用其提供的工具。

## 目标

- 连接外部 MCP Server（filesystem、github、自定义服务等）
- MCP 工具自动合并到 Agent 的工具列表
- MCP 工具在 Agent 页面和 Compare 页面都可用
- 通过配置文件管理 MCP Server 列表

## 架构

```
mcp_servers.json
    ↓
MCPClientManager（启动时加载）
    ↓ 连接每个 MCP Server
MCP Client (stdio/SSE)
    ↓ 发现工具
langchain-mcp-adapters
    ↓ 转换为 LangChain Tool
AgentEngine / CompareEngine
    ↓ 合并内置工具 + MCP 工具
LLM Agent
```

## 配置

### mcp_servers.json

项目根目录下的配置文件：

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "/tmp"],
      "transport": "stdio"
    },
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": { "GITHUB_TOKEN": "your-token" },
      "transport": "stdio"
    },
    "custom-http": {
      "url": "http://localhost:8080/mcp",
      "transport": "sse"
    }
  }
}
```

每个 Server 配置项：
- `command` + `args`：stdio 传输方式的启动命令
- `url`：SSE 传输方式的服务地址
- `env`：环境变量（可选）
- `transport`：`"stdio"` 或 `"sse"`

## 核心组件

### MCPClientManager

新增 `backend/app/services/mcp_manager.py`：

```python
class MCPClientManager:
    def __init__(self, config_path: str = "mcp_servers.json"):
        # 读取配置，为每个 Server 创建 Client

    async def initialize(self):
        # 连接所有 MCP Server，发现工具

    def get_all_tools(self) -> list:
        # 返回所有 MCP 工具（LangChain BaseTool 格式）

    async def close(self):
        # 关闭所有连接
```

### 工具转换

使用 `langchain-mcp-adapters` 库：

```python
from langchain_mcp_adapters.tools import load_mcp_tools

async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        await session.initialize()
        tools = await load_mcp_tools(session)
        # tools 是 LangChain BaseTool 列表
```

每个 MCP 工具自动转换为 LangChain `StructuredTool`：
- `name`：MCP 工具名
- `description`：MCP 工具描述
- `args_schema`：从 MCP `inputSchema` 自动生成 Pydantic 模型
- `_run()`：内部调用 `session.call_tool()`

### Agent 引擎集成

`agent_engine.py` 修改 `_init_tools()`：

```python
def _init_tools(self):
    tools = [CodeExecutionTool(), WebSearchTool(), FileOperationTool(), DatabaseQueryTool()]
    if self.mcp_manager:
        tools.extend(self.mcp_manager.get_all_tools())
    return tools
```

### Compare 引擎集成

`compare_engine.py` 的 `_stream_single_provider()` 中，LLM 调用时传入工具列表，支持工具调用。

## 文件变更

| 文件 | 操作 | 说明 |
|------|------|------|
| `mcp_servers.json` | 新增 | MCP Server 配置 |
| `backend/app/services/mcp_manager.py` | 新增 | MCPClientManager |
| `backend/app/services/agent_engine.py` | 修改 | 集成 MCP 工具 |
| `backend/app/services/compare_engine.py` | 修改 | 集成 MCP 工具到流式对比 |
| `backend/requirements.txt` | 修改 | 添加依赖 |

## 错误处理

| 场景 | 处理方式 |
|------|---------|
| MCP Server 启动失败 | 日志警告，跳过该 Server |
| MCP 工具调用超时 | 返回错误给 LLM |
| 配置文件不存在 | 空配置，仅内置工具 |
| 配置格式错误 | 启动时报错 |
| 连接断开 | 尝试重连，失败则标记不可用 |

## 依赖

```
langchain-mcp-adapters>=0.1.0
mcp>=1.0.0
```

## 实现步骤

1. 添加依赖（langchain-mcp-adapters, mcp）
2. 实现 MCPClientManager
3. 创建示例 mcp_servers.json
4. 改造 AgentEngine 集成 MCP 工具
5. 改造 CompareEngine 集成 MCP 工具
6. 测试：连接 MCP Server、工具发现、工具调用

# MCP 支持 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 为 Agent 引擎添加 MCP 支持，使 Agent 能连接外部 MCP Server 并使用其工具。

**Architecture:** 使用 `langchain-mcp-adapters` 库将 MCP 工具转换为 LangChain BaseTool，与内置工具合并后传递给 Agent。MCPClientManager 负责管理 MCP Server 连接和工具发现。

**Tech Stack:** Python, FastAPI, LangChain, langchain-mcp-adapters, mcp SDK

---

## File Structure

- Create: `backend/app/services/mcp_manager.py` — MCPClientManager 类
- Create: `mcp_servers.json` — MCP Server 配置文件
- Modify: `backend/app/services/agent_engine.py` — 集成 MCP 工具
- Modify: `backend/requirements.txt` — 添加依赖

---

## Task 1: 添加依赖

**Files:**
- Modify: `backend/requirements.txt`

- [ ] **Step 1: 添加 MCP 相关依赖**

在 `requirements.txt` 末尾添加：

```
langchain-mcp-adapters>=0.1.0
mcp>=1.0.0
```

- [ ] **Step 2: 安装依赖**

```bash
cd /Users/silence/projects/model-compare/backend
pip install langchain-mcp-adapters mcp
```

验证安装：
```bash
pip show langchain-mcp-adapters mcp
```

- [ ] **Step 3: Commit**

```bash
cd /Users/silence/projects/model-compare
git add backend/requirements.txt
git commit -m "deps: add langchain-mcp-adapters and mcp SDK"
```

---

## Task 2: 创建 MCPClientManager

**Files:**
- Create: `backend/app/services/mcp_manager.py`

- [ ] **Step 1: 创建 MCPClientManager 类**

```python
import json
import logging
from pathlib import Path
from typing import Optional
from langchain_core.tools import BaseTool

logger = logging.getLogger(__name__)


class MCPClientManager:
    """管理 MCP Server 连接和工具发现"""

    def __init__(self, config_path: str = "mcp_servers.json"):
        self.config_path = config_path
        self.servers: dict = {}  # name -> {client, session, tools}
        self._all_tools: list[BaseTool] = []

    async def initialize(self):
        """读取配置并连接所有 MCP Server"""
        config = self._load_config()
        mcp_servers = config.get("mcpServers", {})

        for name, server_config in mcp_servers.items():
            try:
                await self._connect_server(name, server_config)
            except Exception as e:
                logger.warning(f"Failed to connect MCP server '{name}': {e}")

    def _load_config(self) -> dict:
        """读取 mcp_servers.json 配置文件"""
        config_file = Path(self.config_path)
        if not config_file.exists():
            logger.info(f"MCP config file not found: {self.config_path}, using empty config")
            return {}
        try:
            with open(config_file) as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            logger.error(f"Invalid MCP config file: {e}")
            return {}

    async def _connect_server(self, name: str, config: dict):
        """连接单个 MCP Server 并发现工具"""
        from langchain_mcp_adapters.tools import load_mcp_tools

        transport = config.get("transport", "stdio")

        if transport == "stdio":
            from mcp import ClientSession, StdioServerParameters
            from mcp.client.stdio import stdio_client

            command = config.get("command")
            args = config.get("args", [])
            env = config.get("env")

            if not command:
                raise ValueError(f"MCP server '{name}': command is required for stdio transport")

            server_params = StdioServerParameters(
                command=command,
                args=args,
                env=env,
            )

            # Store connection info for lazy initialization
            self.servers[name] = {
                "config": config,
                "params": server_params,
                "transport": "stdio",
                "tools": [],
                "session": None,
                "cleanup": None,
            }

        elif transport == "sse":
            from mcp.client.sse import sse_client

            url = config.get("url")
            if not url:
                raise ValueError(f"MCP server '{name}': url is required for sse transport")

            self.servers[name] = {
                "config": config,
                "url": url,
                "transport": "sse",
                "tools": [],
                "session": None,
                "cleanup": None,
            }
        else:
            raise ValueError(f"MCP server '{name}': unknown transport '{transport}'")

        # Discover tools
        await self._discover_tools(name)

    async def _discover_tools(self, name: str):
        """发现 MCP Server 提供的工具"""
        from langchain_mcp_adapters.tools import load_mcp_tools

        server = self.servers[name]

        try:
            if server["transport"] == "stdio":
                from mcp import ClientSession
                from mcp.client.stdio import stdio_client

                read, write = await stdio_client(server["params"]).__aenter__()
                session = ClientSession(read, write)
                await session.__aenter__()
                await session.initialize()

                tools = await load_mcp_tools(session)

                server["session"] = session
                server["read"] = read
                server["write"] = write
                server["tools"] = tools
                self._all_tools.extend(tools)

                logger.info(f"MCP server '{name}': loaded {len(tools)} tools")

            elif server["transport"] == "sse":
                from mcp import ClientSession
                from mcp.client.sse import sse_client

                read, write = await sse_client(server["url"]).__aenter__()
                session = ClientSession(read, write)
                await session.__aenter__()
                await session.initialize()

                tools = await load_mcp_tools(session)

                server["session"] = session
                server["read"] = read
                server["write"] = write
                server["tools"] = tools
                self._all_tools.extend(tools)

                logger.info(f"MCP server '{name}': loaded {len(tools)} tools")

        except Exception as e:
            logger.warning(f"Failed to discover tools for MCP server '{name}': {e}")
            server["tools"] = []

    def get_all_tools(self) -> list[BaseTool]:
        """返回所有 MCP 工具"""
        return self._all_tools

    def get_tools_for_server(self, name: str) -> list[BaseTool]:
        """返回指定 Server 的工具"""
        server = self.servers.get(name)
        return server["tools"] if server else []

    async def close(self):
        """关闭所有 MCP 连接"""
        for name, server in self.servers.items():
            try:
                session = server.get("session")
                if session:
                    await session.__aexit__(None, None, None)
                logger.info(f"Closed MCP server '{name}'")
            except Exception as e:
                logger.warning(f"Error closing MCP server '{name}': {e}")
        self.servers.clear()
        self._all_tools.clear()
```

- [ ] **Step 2: 验证语法**

```bash
cd /Users/silence/projects/model-compare/backend
python -c "from app.services.mcp_manager import MCPClientManager; print('OK')"
```

- [ ] **Step 3: Commit**

```bash
cd /Users/silence/projects/model-compare
git add backend/app/services/mcp_manager.py
git commit -m "feat: add MCPClientManager for MCP server connections"
```

---

## Task 3: 创建 MCP 配置文件

**Files:**
- Create: `mcp_servers.json`

- [ ] **Step 1: 创建示例配置文件**

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "/tmp"],
      "transport": "stdio"
    }
  }
}
```

- [ ] **Step 2: 验证配置文件格式**

```bash
cd /Users/silence/projects/model-compare
python -c "import json; json.load(open('mcp_servers.json')); print('Valid JSON')"
```

- [ ] **Step 3: Commit**

```bash
cd /Users/silence/projects/model-compare
git add mcp_servers.json
git commit -m "feat: add MCP server configuration file"
```

---

## Task 4: 改造 AgentEngine 集成 MCP 工具

**Files:**
- Modify: `backend/app/services/agent_engine.py`

- [ ] **Step 1: 修改 AgentEngine 支持 MCP**

当前文件内容：
```python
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
    # ... rest of file
```

替换为：
```python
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
        # 合并 MCP 工具
        if self.mcp_manager:
            mcp_tools = self.mcp_manager.get_all_tools()
            if mcp_tools:
                tools.extend(mcp_tools)
        return tools

    # ... rest of file unchanged
```

- [ ] **Step 2: 验证语法**

```bash
cd /Users/silence/projects/model-compare/backend
python -c "from app.services.agent_engine import AgentEngine; print('OK')"
```

- [ ] **Step 3: Commit**

```bash
cd /Users/silence/projects/model-compare
git add backend/app/services/agent_engine.py
git commit -m "feat: integrate MCP tools into AgentEngine"
```

---

## Task 5: 在应用启动时初始化 MCP

**Files:**
- Modify: `backend/app/main.py`

当前 main.py 内容：
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import init_db
from app.routers import providers, eval_sets, compare, agent

app = FastAPI(title="Model Compare API", version="0.1.0")
# ... middleware ...
app.include_router(providers.router, prefix="/api", tags=["providers"])
app.include_router(eval_sets.router, prefix="/api", tags=["eval-sets"])
app.include_router(compare.router, prefix="/api", tags=["compare"])
app.include_router(agent.router, prefix="/api", tags=["agent"])

@app.on_event("startup")
async def startup():
    init_db()

@app.get("/")
async def root():
    return {"message": "Model Compare API"}
```

- [ ] **Step 1: 添加 MCP 初始化到 main.py**

将 main.py 修改为：

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import init_db
from app.routers import providers, eval_sets, compare, agent
from app.services.mcp_manager import MCPClientManager

# 全局 MCP 管理器
mcp_manager = MCPClientManager()

app = FastAPI(title="Model Compare API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(providers.router, prefix="/api", tags=["providers"])
app.include_router(eval_sets.router, prefix="/api", tags=["eval-sets"])
app.include_router(compare.router, prefix="/api", tags=["compare"])
app.include_router(agent.router, prefix="/api", tags=["agent"])


@app.on_event("startup")
async def startup():
    init_db()
    await mcp_manager.initialize()


@app.on_event("shutdown")
async def shutdown():
    await mcp_manager.close()


@app.get("/")
async def root():
    return {"message": "Model Compare API"}
```

- [ ] **Step 2: 修改 Agent 路由传入 mcp_manager**

在 `backend/app/routers/agent.py` 中，找到创建 AgentEngine 的地方，传入 mcp_manager：

```python
from app.main import mcp_manager

# 创建 AgentEngine 时传入 mcp_manager
engine = AgentEngine(provider_manager, mcp_manager=mcp_manager)
```

- [ ] **Step 3: 验证启动**

```bash
cd /Users/silence/projects/model-compare/backend
uvicorn app.main:app --port 8000 &
sleep 3
curl http://localhost:8000/docs
kill %1
```

- [ ] **Step 4: Commit**

```bash
cd /Users/silence/projects/model-compare
git add backend/app/main.py backend/app/routers/agent.py
git commit -m "feat: initialize MCPClientManager on app startup"
```

---

## Task 6: 集成测试

- [ ] **Step 1: 启动后端并测试 MCP 工具发现**

```bash
cd /Users/silence/projects/model-compare/backend
uvicorn app.main:app --reload --port 8000
```

检查日志中是否有 MCP server 连接成功的信息。

- [ ] **Step 2: 通过 Agent API 测试 MCP 工具调用**

```bash
curl -X POST http://localhost:8000/api/agent/chat \
  -H "Content-Type: application/json" \
  -d '{
    "provider_id": "YOUR_PROVIDER_ID",
    "model": "YOUR_MODEL",
    "message": "列出 /tmp 目录下的文件"
  }'
```

验证 Agent 能使用 MCP filesystem 工具列出文件。

- [ ] **Step 3: 测试无配置文件时的降级**

```bash
cd /Users/silence/projects/model-compare
mv mcp_servers.json mcp_servers.json.bak
# 重启后端，验证仍可用（仅内置工具）
mv mcp_servers.json.bak mcp_servers.json
```

# Model Compare - 系统设计文档

## 1. 项目概述

### 1.1 目标
构建一个 AI 模型对比工具，支持：
- 连接多个 Provider 和模型
- 同一 Prompt 的生成效果并排对比
- 管理私人评测集
- 基础 Agent 能力（Tool Use、Multi-Agent、多轮对话）

### 1.2 用户
个人开发者

## 2. 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python + FastAPI + LangChain |
| 前端 | React + TypeScript + Tailwind CSS |
| 存储 | SQLite |
| AI SDK | OpenAI SDK + Anthropic SDK |
| 搜索 API | Tavily（需要 API key） |

## 3. 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                      │
├─────────────────────────────────────────────────────────┤
│  Config  │  EvalSet  │  Compare  │  Agent Chat  │  History │
└─────────────────────────────────────────────────────────┘
                           │
                    REST API + WebSocket
                           │
┌─────────────────────────────────────────────────────────┐
│                   Backend (FastAPI)                      │
├─────────────────────────────────────────────────────────┤
│  Provider   │  EvalSet   │  Compare   │  Agent    │  History  │
│  Manager    │  Manager   │  Engine    │  Engine   │  Manager  │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                   AI Layer (LangChain)                   │
├─────────────────────────────────────────────────────────┤
│  OpenAI SDK  │  Anthropic SDK  │  Tools  │  Agent Chain │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                    Storage (SQLite)                      │
├─────────────────────────────────────────────────────────┤
│  providers  │  eval_sets  │  eval_cases  │  results  │  history │
└─────────────────────────────────────────────────────────┘
```

## 4. 核心模块设计

### 4.1 Provider Manager

管理不同 AI Provider 的配置和连接。

```python
class Provider:
    id: str
    name: str
    sdk_type: Literal["openai", "anthropic"]
    base_url: str
    api_key: str
    models: list[str]

class ProviderManager:
    def add_provider(config: Provider) -> None
    def remove_provider(id: str) -> None
    def list_providers() -> list[Provider]
    def get_llm(provider_id: str, model: str) -> BaseLLM
```

**设计要点：**
- 支持 OpenAI 和 Anthropic 两种 SDK
- 通过 base_url 支持兼容 OpenAI 格式的国内模型
- 配置持久化到 SQLite

### 4.2 EvalSet Manager

管理评测集和评测用例。

```python
class EvalSet:
    id: str
    name: str
    description: str
    category: str  # 分类标签
    created_at: datetime

class EvalCase:
    id: str
    eval_set_id: str
    prompt: str
    expected_output: str | None  # 可选的期望输出
    tags: list[str]
    created_at: datetime

class EvalSetManager:
    def create_eval_set(name, category, description) -> EvalSet
    def add_case(eval_set_id, prompt, expected_output, tags) -> EvalCase
    def list_eval_sets(category: str | None) -> list[EvalSet]
    def get_cases(eval_set_id: str) -> list[EvalCase]
    def delete_case(case_id: str) -> None
```

**设计要点：**
- 支持分类分组（category）
- 每个 case 有可选的期望输出
- 支持标签系统

### 4.3 Compare Engine

核心对比引擎，并发调用多个模型并收集结果。

```python
class CompareResult:
    case_id: str
    provider_id: str
    model: str
    response: str
    latency_ms: int
    token_usage: dict
    created_at: datetime

class CompareEngine:
    async def run_compare(
        case: EvalCase,
        providers: list[tuple[str, str]]  # (provider_id, model)
    ) -> list[CompareResult]:
        """并发调用多个模型，返回结果列表"""

    async def run_batch_compare(
        cases: list[EvalCase],
        providers: list[tuple[str, str]]
    ) -> dict[str, list[CompareResult]]:
        """批量对比多个 case"""
```

**设计要点：**
- 使用 `asyncio.gather()` 并发调用
- 记录延迟和 token 使用量
- 结果持久化到 SQLite

### 4.4 Agent Engine

基于 LangChain 的 Agent 引擎，支持 Tool Use 和链式调用。

```python
class AgentEngine:
    def __init__(self, llm: BaseLLM):
        self.tools = self._init_tools()
        self.agent = self._create_agent()

    def _init_tools(self) -> list[BaseTool]:
        """初始化工具集"""
        return [
            CodeExecutionTool(),
            WebSearchTool(),
            FileOperationTool(),
            DatabaseQueryTool(),
        ]

    def _create_agent(self) -> AgentExecutor:
        """创建 LangChain Agent"""

    async def chat(self, message: str, history: list) -> str:
        """单轮对话"""

    async def chain_call(
        self,
        agents: list[str],
        message: str
    ) -> str:
        """链式调用多个 Agent"""
```

**Tool 实现：**

| Tool | 实现方式 | 依赖 |
|------|----------|------|
| CodeExecutionTool | subprocess 执行 Python 代码 | 无 |
| WebSearchTool | 调用 Tavily API | 需要 TAVILY_API_KEY |
| FileOperationTool | 本地文件读写 | 无 |
| DatabaseQueryTool | SQLite 查询 | 无 |

**Multi-Agent 链式调用：**
```python
# 示例：研究员 Agent → 编辑 Agent
result = await agent_engine.chain_call(
    agents=["researcher", "editor"],
    message="研究 AI Agent 框架的最新进展"
)
```

### 4.5 History Manager

管理对话历史和对比结果。

```python
class HistoryManager:
    def save_conversation(messages: list[dict]) -> str
    def get_conversation(conversation_id: str) -> list[dict]
    def list_conversations(limit: int) -> list[dict]
    def save_compare_result(result: CompareResult) -> None
    def get_compare_results(case_id: str) -> list[CompareResult]
```

## 5. 数据模型

```sql
-- Provider 配置
CREATE TABLE providers (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    sdk_type TEXT NOT NULL,  -- "openai" or "anthropic"
    base_url TEXT NOT NULL,
    api_key TEXT NOT NULL,
    models TEXT,  -- JSON array
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 评测集
CREATE TABLE eval_sets (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    category TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 评测用例
CREATE TABLE eval_cases (
    id TEXT PRIMARY KEY,
    eval_set_id TEXT NOT NULL,
    prompt TEXT NOT NULL,
    expected_output TEXT,
    tags TEXT,  -- JSON array
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (eval_set_id) REFERENCES eval_sets(id)
);

-- 对比结果
CREATE TABLE compare_results (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL,
    provider_id TEXT NOT NULL,
    model TEXT NOT NULL,
    response TEXT NOT NULL,
    latency_ms INTEGER,
    token_usage TEXT,  -- JSON
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (case_id) REFERENCES eval_cases(id),
    FOREIGN KEY (provider_id) REFERENCES providers(id)
);

-- 对话历史
CREATE TABLE conversations (
    id TEXT PRIMARY KEY,
    title TEXT,
    messages TEXT,  -- JSON array
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 6. API 设计

### 6.1 Provider API

```
POST   /api/providers          # 添加 provider
GET    /api/providers          # 列出所有 provider
PUT    /api/providers/{id}     # 更新 provider
DELETE /api/providers/{id}     # 删除 provider
```

### 6.2 EvalSet API

```
POST   /api/eval-sets                  # 创建评测集
GET    /api/eval-sets                  # 列出评测集
GET    /api/eval-sets/{id}/cases       # 获取评测用例
POST   /api/eval-sets/{id}/cases       # 添加评测用例
DELETE /api/eval-cases/{id}            # 删除评测用例
```

### 6.3 Compare API

```
POST   /api/compare                    # 执行对比
GET    /api/compare/results/{case_id}  # 获取对比结果
```

### 6.4 Agent API

```
POST   /api/agent/chat                 # 单轮对话
POST   /api/agent/chain                # 链式调用
GET    /api/agent/history              # 对话历史
```

## 7. 前端页面

| 页面 | 功能 |
|------|------|
| `/` | 首页，展示最近的对比结果 |
| `/config` | Provider 配置管理 |
| `/eval-sets` | 评测集列表和管理 |
| `/compare` | 执行对比，展示并排结果 |
| `/agent` | Agent 对话界面 |
| `/history` | 历史记录 |

## 8. 目录结构

```
model-compare/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI 入口
│   │   ├── config.py            # 配置
│   │   ├── database.py          # 数据库连接
│   │   ├── models/              # 数据模型
│   │   │   ├── provider.py
│   │   │   ├── eval_set.py
│   │   │   └── history.py
│   │   ├── routers/             # API 路由
│   │   │   ├── providers.py
│   │   │   ├── eval_sets.py
│   │   │   ├── compare.py
│   │   │   └── agent.py
│   │   ├── services/            # 业务逻辑
│   │   │   ├── provider_manager.py
│   │   │   ├── eval_set_manager.py
│   │   │   ├── compare_engine.py
│   │   │   ├── agent_engine.py
│   │   │   └── history_manager.py
│   │   └── tools/               # Agent 工具
│   │       ├── code_execution.py
│   │       ├── web_search.py
│   │       ├── file_operation.py
│   │       └── database_query.py
│   ├── requirements.txt
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── types/
│   ├── package.json
│   └── tsconfig.json
├── docs/
│   └── superpowers/
│       └── specs/
│           └── 2026-04-25-model-compare-design.md
└── README.md
```

## 9. 启动方式

### 9.1 环境变量

```bash
# .env 文件
TAVILY_API_KEY=your_tavily_api_key  # 可选，用于 WebSearchTool
```

### 9.2 启动命令

```bash
# 后端
cd backend
pip install -r requirements.txt
cp .env.example .env  # 配置环境变量
uvicorn app.main:app --reload --port 8000

# 前端
cd frontend
npm install
npm run dev
```

## 10. 未来扩展

- [ ] 支持更多 SDK（如 Google Gemini）
- [ ] 添加评分系统
- [ ] 导出对比报告
- [ ] 支持流式输出
- [ ] 添加更多 Agent 工具

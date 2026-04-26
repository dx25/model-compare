# Model Compare

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Node 18+](https://img.shields.io/badge/node-18+-green.svg)](https://nodejs.org/)

多模型 AI 对比工具，支持多个 Provider 并排流式输出、多轮对话、MCP 工具协议和 Agent 能力，方便直观地比较不同模型的生成效果。

## 功能特性

- **多 Provider 并排对比** — 同时向多个模型发送请求，流式输出并排显示
- **多轮对话** — 支持上下文连续对话，测试模型的多轮理解能力
- **MCP 工具协议** — 通过 `mcp_servers.json` 配置 MCP 服务器，扩展模型能力
- **Agent 工具调用** — 支持代码执行、网页搜索、文件操作、数据库查询等工具
- **评测集管理** — 创建和管理评测用例，批量测试模型表现
- **会话历史** — 保存对话记录，随时回溯查看
- **兼容 OpenAI 格式** — 通过配置 baseUrl 连接 OpenAI、Anthropic 及国内各类兼容模型

## 快速开始

### 环境要求

- Python 3.11+
- Node 18+
- npm 或 pnpm

### 后端

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 填写必要的 API Key

# 启动服务
uvicorn app.main:app --reload --port 8000
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:5173

### 环境变量

复制 `backend/.env.example` 到 `backend/.env`，按需配置：

| 变量 | 说明 | 必填 |
|------|------|------|
| `DATABASE_URL` | SQLite 数据库路径 | 否（有默认值） |
| `TAVILY_API_KEY` | Tavily 搜索 API Key，用于 Agent 网页搜索 | 否 |

各 Provider 的 API Key 在前端界面中配置，无需写入 `.env`。

## 技术架构

```
┌──────────────┐     HTTP/WS      ┌──────────────┐
│              │ ◄──────────────► │              │
│  React + TS  │                  │   FastAPI    │
│  Tailwind CSS│                  │  LangChain   │
│              │                  │  SQLite      │
└──────────────┘                  └──────────────┘
     前端                              后端
```

- **后端**: FastAPI + LangChain + SQLite，提供 REST API 和流式响应
- **前端**: React + TypeScript + Tailwind CSS，单页应用
- **AI 集成**: LangChain 统一调用 OpenAI / Anthropic 及兼容接口

## API 文档

启动后端后访问 Swagger UI：

```
http://localhost:8000/docs
```

## MCP 配置

在项目根目录的 `mcp_servers.json` 中配置 MCP 服务器，模型调用工具时会自动连接对应的 MCP 服务：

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

支持 `stdio` 和 `sse` 两种传输方式。详见 [Model Context Protocol 文档](https://modelcontextprotocol.io)。

## 目录结构

```
model-compare/
├── backend/            # FastAPI 后端
│   ├── app/            # 路由、服务、模型
│   ├── requirements.txt
│   └── .env.example
├── frontend/           # React 前端
│   ├── src/
│   └── package.json
├── mcp_servers.json    # MCP 服务器配置
└── docs/               # 文档
```

## License

[MIT](./LICENSE)

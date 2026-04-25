# Model Compare

AI 模型对比工具，支持多 Provider 连接、并排对比、评测集管理和基础 Agent 能力。

## 功能特性

- 支持 OpenAI 和 Anthropic SDK
- 通过配置 baseUrl 连接兼容 OpenAI 格式的国内模型
- 并排对比多个模型的生成效果
- 管理评测集和评测用例
- 基础 Agent 能力（Tool Use、链式调用、多轮对话）

## 快速开始

### 后端

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:5173

## 技术栈

- **后端**: Python + FastAPI + LangChain
- **前端**: React + TypeScript + Tailwind CSS
- **存储**: SQLite

## 目录结构

```
model-compare/
├── backend/          # 后端服务
├── frontend/         # 前端应用
└── docs/             # 文档
```

## API 文档

启动后端后访问 http://localhost:8000/docs

# Model Compare 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建一个 AI 模型对比工具，支持多 Provider 连接、并排对比、评测集管理和基础 Agent 能力

**Architecture:** 前后端分离架构，后端使用 Python + FastAPI + LangChain，前端使用 React + TypeScript，存储使用 SQLite

**Tech Stack:** Python, FastAPI, LangChain, React, TypeScript, Tailwind CSS, SQLite

---

## 文件结构

```
model-compare/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── provider.py
│   │   │   ├── eval_set.py
│   │   │   └── history.py
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── providers.py
│   │   │   ├── eval_sets.py
│   │   │   ├── compare.py
│   │   │   └── agent.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── provider_manager.py
│   │   │   ├── eval_set_manager.py
│   │   │   ├── compare_engine.py
│   │   │   ├── agent_engine.py
│   │   │   └── history_manager.py
│   │   └── tools/
│   │       ├── __init__.py
│   │       ├── code_execution.py
│   │       ├── web_search.py
│   │       ├── file_operation.py
│   │       └── database_query.py
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── test_providers.py
│   │   ├── test_eval_sets.py
│   │   ├── test_compare.py
│   │   └── test_agent.py
│   ├── requirements.txt
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Layout.tsx
│   │   │   ├── ProviderForm.tsx
│   │   │   ├── EvalSetList.tsx
│   │   │   ├── CompareView.tsx
│   │   │   └── AgentChat.tsx
│   │   ├── pages/
│   │   │   ├── Home.tsx
│   │   │   ├── Config.tsx
│   │   │   ├── EvalSets.tsx
│   │   │   ├── Compare.tsx
│   │   │   ├── Agent.tsx
│   │   │   └── History.tsx
│   │   ├── services/
│   │   │   └── api.ts
│   │   ├── types/
│   │   │   └── index.ts
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   └── vite.config.ts
├── docs/
│   └── superpowers/
│       ├── specs/
│       │   └── 2026-04-25-model-compare-design.md
│       └── plans/
│           └── 2026-04-25-model-compare.md
└── README.md
```

---

## Task 1: 初始化后端项目

**Files:**
- Create: `backend/requirements.txt`
- Create: `backend/pyproject.toml`
- Create: `backend/app/__init__.py`
- Create: `backend/app/config.py`
- Create: `backend/app/database.py`
- Create: `backend/app/main.py`
- Create: `backend/tests/__init__.py`
- Create: `backend/tests/conftest.py`

- [ ] **Step 1: 创建 requirements.txt**

```
fastapi==0.109.0
uvicorn==0.27.0
langchain==0.1.4
langchain-openai==0.0.5
langchain-anthropic==0.0.4
openai==1.12.0
anthropic==0.18.0
pydantic==2.6.0
python-dotenv==1.0.0
httpx==0.26.0
tavily-python==0.3.1
pytest==7.4.4
pytest-asyncio==0.23.0
```

- [ ] **Step 2: 创建 pyproject.toml**

```toml
[project]
name = "model-compare-backend"
version = "0.1.0"
description = "Model Compare Backend"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.109.0",
    "uvicorn>=0.27.0",
    "langchain>=0.1.4",
    "langchain-openai>=0.0.5",
    "langchain-anthropic>=0.0.4",
    "openai>=1.12.0",
    "anthropic>=0.18.0",
    "pydantic>=2.6.0",
    "python-dotenv>=1.0.0",
    "httpx>=0.26.0",
    "tavily-python>=0.3.1",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.4.4",
    "pytest-asyncio>=0.23.0",
]
```

- [ ] **Step 3: 创建 app/__init__.py**

```python
```

- [ ] **Step 4: 创建 app/config.py**

```python
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    database_url: str = "sqlite:///./model_compare.db"
    tavily_api_key: str = ""
    
    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
```

- [ ] **Step 5: 创建 app/database.py**

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import get_settings

settings = get_settings()
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    Base.metadata.create_all(bind=engine)
```

- [ ] **Step 6: 创建 app/main.py**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import init_db
from app.routers import providers, eval_sets, compare, agent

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


@app.get("/")
async def root():
    return {"message": "Model Compare API"}
```

- [ ] **Step 7: 创建 tests/__init__.py**

```python
```

- [ ] **Step 8: 创建 tests/conftest.py**

```python
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
```

- [ ] **Step 9: 安装依赖并测试**

Run: `cd backend && pip install -e ".[dev]"`
Expected: 成功安装所有依赖

- [ ] **Step 10: 运行测试验证项目结构**

Run: `cd backend && pytest -v`
Expected: 无测试文件，但 pytest 能正常运行

- [ ] **Step 11: 提交**

```bash
git add backend/
git commit -m "feat: initialize backend project structure"
```

---

## Task 2: 实现 Provider 模型和服务

**Files:**
- Create: `backend/app/models/__init__.py`
- Create: `backend/app/models/provider.py`
- Create: `backend/app/services/__init__.py`
- Create: `backend/app/services/provider_manager.py`
- Create: `backend/tests/test_providers.py`

- [ ] **Step 1: 创建 models/__init__.py**

```python
from app.models.provider import Provider
from app.models.eval_set import EvalSet, EvalCase
from app.models.history import Conversation

__all__ = ["Provider", "EvalSet", "EvalCase", "Conversation"]
```

- [ ] **Step 2: 创建 models/provider.py**

```python
from sqlalchemy import Column, String, JSON
from app.database import Base


class Provider(Base):
    __tablename__ = "providers"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    sdk_type = Column(String, nullable=False)  # "openai" or "anthropic"
    base_url = Column(String, nullable=False)
    api_key = Column(String, nullable=False)
    models = Column(JSON, default=list)
```

- [ ] **Step 3: 创建 services/__init__.py**

```python
```

- [ ] **Step 4: 创建 services/provider_manager.py**

```python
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
```

- [ ] **Step 5: 创建 tests/test_providers.py**

```python
import pytest
from app.services.provider_manager import ProviderManager, ProviderConfig


def test_add_provider(client, db_session):
    manager = ProviderManager(db_session)
    config = ProviderConfig(
        name="OpenAI",
        sdk_type="openai",
        base_url="https://api.openai.com/v1",
        api_key="test-key",
        models=["gpt-4", "gpt-3.5-turbo"]
    )
    provider = manager.add_provider(config)
    assert provider.name == "OpenAI"
    assert provider.sdk_type == "openai"
    assert provider.id is not None


def test_list_providers(client, db_session):
    manager = ProviderManager(db_session)
    config1 = ProviderConfig(
        name="OpenAI",
        sdk_type="openai",
        base_url="https://api.openai.com/v1",
        api_key="key1",
        models=["gpt-4"]
    )
    config2 = ProviderConfig(
        name="Anthropic",
        sdk_type="anthropic",
        base_url="https://api.anthropic.com",
        api_key="key2",
        models=["claude-3"]
    )
    manager.add_provider(config1)
    manager.add_provider(config2)
    providers = manager.list_providers()
    assert len(providers) == 2


def test_remove_provider(client, db_session):
    manager = ProviderManager(db_session)
    config = ProviderConfig(
        name="OpenAI",
        sdk_type="openai",
        base_url="https://api.openai.com/v1",
        api_key="test-key",
        models=["gpt-4"]
    )
    provider = manager.add_provider(config)
    manager.remove_provider(provider.id)
    assert manager.get_provider(provider.id) is None


def test_update_provider(client, db_session):
    manager = ProviderManager(db_session)
    config = ProviderConfig(
        name="OpenAI",
        sdk_type="openai",
        base_url="https://api.openai.com/v1",
        api_key="old-key",
        models=["gpt-4"]
    )
    provider = manager.add_provider(config)
    
    new_config = ProviderConfig(
        name="OpenAI Updated",
        sdk_type="openai",
        base_url="https://api.openai.com/v1",
        api_key="new-key",
        models=["gpt-4", "gpt-4-turbo"]
    )
    updated = manager.update_provider(provider.id, new_config)
    assert updated.name == "OpenAI Updated"
    assert updated.api_key == "new-key"
```

- [ ] **Step 6: 运行测试**

Run: `cd backend && pytest tests/test_providers.py -v`
Expected: 所有测试通过

- [ ] **Step 7: 提交**

```bash
git add backend/app/models/provider.py backend/app/services/provider_manager.py backend/tests/test_providers.py
git commit -m "feat: implement provider model and service"
```

---

## Task 3: 实现 Provider API 路由

**Files:**
- Create: `backend/app/routers/__init__.py`
- Create: `backend/app/routers/providers.py`
- Update: `backend/tests/test_providers.py`

- [ ] **Step 1: 创建 routers/__init__.py**

```python
```

- [ ] **Step 2: 创建 routers/providers.py**

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.provider_manager import ProviderManager, ProviderConfig

router = APIRouter()


@router.post("/providers")
async def create_provider(config: ProviderConfig, db: Session = Depends(get_db)):
    manager = ProviderManager(db)
    provider = manager.add_provider(config)
    return provider


@router.get("/providers")
async def list_providers(db: Session = Depends(get_db)):
    manager = ProviderManager(db)
    return manager.list_providers()


@router.get("/providers/{provider_id}")
async def get_provider(provider_id: str, db: Session = Depends(get_db)):
    manager = ProviderManager(db)
    provider = manager.get_provider(provider_id)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    return provider


@router.put("/providers/{provider_id}")
async def update_provider(
    provider_id: str,
    config: ProviderConfig,
    db: Session = Depends(get_db)
):
    manager = ProviderManager(db)
    provider = manager.update_provider(provider_id, config)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    return provider


@router.delete("/providers/{provider_id}")
async def delete_provider(provider_id: str, db: Session = Depends(get_db)):
    manager = ProviderManager(db)
    provider = manager.get_provider(provider_id)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    manager.remove_provider(provider_id)
    return {"message": "Provider deleted"}
```

- [ ] **Step 3: 更新 tests/test_providers.py 添加 API 测试**

```python
# 在文件末尾添加

def test_create_provider_api(client):
    response = client.post("/api/providers", json={
        "name": "OpenAI",
        "sdk_type": "openai",
        "base_url": "https://api.openai.com/v1",
        "api_key": "test-key",
        "models": ["gpt-4"]
    })
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "OpenAI"
    assert "id" in data


def test_list_providers_api(client):
    # 先创建一个
    client.post("/api/providers", json={
        "name": "OpenAI",
        "sdk_type": "openai",
        "base_url": "https://api.openai.com/v1",
        "api_key": "key1",
        "models": ["gpt-4"]
    })
    response = client.get("/api/providers")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1


def test_delete_provider_api(client):
    # 先创建一个
    create_response = client.post("/api/providers", json={
        "name": "OpenAI",
        "sdk_type": "openai",
        "base_url": "https://api.openai.com/v1",
        "api_key": "test-key",
        "models": ["gpt-4"]
    })
    provider_id = create_response.json()["id"]
    
    # 删除
    delete_response = client.delete(f"/api/providers/{provider_id}")
    assert delete_response.status_code == 200
    
    # 验证已删除
    get_response = client.get(f"/api/providers/{provider_id}")
    assert get_response.status_code == 404
```

- [ ] **Step 4: 运行测试**

Run: `cd backend && pytest tests/test_providers.py -v`
Expected: 所有测试通过

- [ ] **Step 5: 提交**

```bash
git add backend/app/routers/providers.py backend/tests/test_providers.py
git commit -m "feat: implement provider API routes"
```

---

## Task 4: 实现 EvalSet 模型和服务

**Files:**
- Create: `backend/app/models/eval_set.py`
- Create: `backend/app/services/eval_set_manager.py`
- Create: `backend/tests/test_eval_sets.py`

- [ ] **Step 1: 创建 models/eval_set.py**

```python
from sqlalchemy import Column, String, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class EvalSet(Base):
    __tablename__ = "eval_sets"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, default="")
    category = Column(String, index=True)
    cases = relationship("EvalCase", back_populates="eval_set")


class EvalCase(Base):
    __tablename__ = "eval_cases"

    id = Column(String, primary_key=True, index=True)
    eval_set_id = Column(String, ForeignKey("eval_sets.id"), nullable=False)
    prompt = Column(String, nullable=False)
    expected_output = Column(String, nullable=True)
    tags = Column(JSON, default=list)
    eval_set = relationship("EvalSet", back_populates="cases")
```

- [ ] **Step 2: 创建 services/eval_set_manager.py**

```python
import uuid
from sqlalchemy.orm import Session
from app.models.eval_set import EvalSet, EvalCase


class EvalSetManager:
    def __init__(self, db: Session):
        self.db = db

    def create_eval_set(
        self,
        name: str,
        category: str,
        description: str = ""
    ) -> EvalSet:
        eval_set = EvalSet(
            id=str(uuid.uuid4()),
            name=name,
            category=category,
            description=description
        )
        self.db.add(eval_set)
        self.db.commit()
        self.db.refresh(eval_set)
        return eval_set

    def list_eval_sets(self, category: str | None = None) -> list[EvalSet]:
        query = self.db.query(EvalSet)
        if category:
            query = query.filter(EvalSet.category == category)
        return query.all()

    def get_eval_set(self, eval_set_id: str) -> EvalSet | None:
        return self.db.query(EvalSet).filter(EvalSet.id == eval_set_id).first()

    def delete_eval_set(self, eval_set_id: str) -> None:
        eval_set = self.get_eval_set(eval_set_id)
        if eval_set:
            self.db.delete(eval_set)
            self.db.commit()

    def add_case(
        self,
        eval_set_id: str,
        prompt: str,
        expected_output: str | None = None,
        tags: list[str] = []
    ) -> EvalCase:
        case = EvalCase(
            id=str(uuid.uuid4()),
            eval_set_id=eval_set_id,
            prompt=prompt,
            expected_output=expected_output,
            tags=tags
        )
        self.db.add(case)
        self.db.commit()
        self.db.refresh(case)
        return case

    def get_cases(self, eval_set_id: str) -> list[EvalCase]:
        return self.db.query(EvalCase).filter(
            EvalCase.eval_set_id == eval_set_id
        ).all()

    def get_case(self, case_id: str) -> EvalCase | None:
        return self.db.query(EvalCase).filter(EvalCase.id == case_id).first()

    def delete_case(self, case_id: str) -> None:
        case = self.get_case(case_id)
        if case:
            self.db.delete(case)
            self.db.commit()
```

- [ ] **Step 3: 创建 tests/test_eval_sets.py**

```python
import pytest
from app.services.eval_set_manager import EvalSetManager


def test_create_eval_set(client, db_session):
    manager = EvalSetManager(db_session)
    eval_set = manager.create_eval_set(
        name="Code Generation",
        category="coding",
        description="Test code generation capabilities"
    )
    assert eval_set.name == "Code Generation"
    assert eval_set.category == "coding"


def test_list_eval_sets(client, db_session):
    manager = EvalSetManager(db_session)
    manager.create_eval_set(name="Set 1", category="coding")
    manager.create_eval_set(name="Set 2", category="coding")
    manager.create_eval_set(name="Set 3", category="writing")
    
    # 列出所有
    all_sets = manager.list_eval_sets()
    assert len(all_sets) == 3
    
    # 按分类过滤
    coding_sets = manager.list_eval_sets(category="coding")
    assert len(coding_sets) == 2


def test_add_case(client, db_session):
    manager = EvalSetManager(db_session)
    eval_set = manager.create_eval_set(name="Test Set", category="test")
    
    case = manager.add_case(
        eval_set_id=eval_set.id,
        prompt="Write a hello world program",
        expected_output='print("Hello, World!")',
        tags=["python", "basic"]
    )
    assert case.prompt == "Write a hello world program"
    assert case.tags == ["python", "basic"]


def test_get_cases(client, db_session):
    manager = EvalSetManager(db_session)
    eval_set = manager.create_eval_set(name="Test Set", category="test")
    
    manager.add_case(eval_set_id=eval_set.id, prompt="Case 1")
    manager.add_case(eval_set_id=eval_set.id, prompt="Case 2")
    manager.add_case(eval_set_id=eval_set.id, prompt="Case 3")
    
    cases = manager.get_cases(eval_set.id)
    assert len(cases) == 3


def test_delete_case(client, db_session):
    manager = EvalSetManager(db_session)
    eval_set = manager.create_eval_set(name="Test Set", category="test")
    case = manager.add_case(eval_set_id=eval_set.id, prompt="To delete")
    
    manager.delete_case(case.id)
    assert manager.get_case(case.id) is None
```

- [ ] **Step 4: 运行测试**

Run: `cd backend && pytest tests/test_eval_sets.py -v`
Expected: 所有测试通过

- [ ] **Step 5: 提交**

```bash
git add backend/app/models/eval_set.py backend/app/services/eval_set_manager.py backend/tests/test_eval_sets.py
git commit -m "feat: implement eval set model and service"
```

---

## Task 5: 实现 EvalSet API 路由

**Files:**
- Create: `backend/app/routers/eval_sets.py`
- Update: `backend/tests/test_eval_sets.py`

- [ ] **Step 1: 创建 routers/eval_sets.py**

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.services.eval_set_manager import EvalSetManager

router = APIRouter()


class EvalSetCreate(BaseModel):
    name: str
    category: str
    description: str = ""


class EvalCaseCreate(BaseModel):
    prompt: str
    expected_output: str | None = None
    tags: list[str] = []


@router.post("/eval-sets")
async def create_eval_set(config: EvalSetCreate, db: Session = Depends(get_db)):
    manager = EvalSetManager(db)
    return manager.create_eval_set(
        name=config.name,
        category=config.category,
        description=config.description
    )


@router.get("/eval-sets")
async def list_eval_sets(category: str | None = None, db: Session = Depends(get_db)):
    manager = EvalSetManager(db)
    return manager.list_eval_sets(category=category)


@router.get("/eval-sets/{eval_set_id}")
async def get_eval_set(eval_set_id: str, db: Session = Depends(get_db)):
    manager = EvalSetManager(db)
    eval_set = manager.get_eval_set(eval_set_id)
    if not eval_set:
        raise HTTPException(status_code=404, detail="Eval set not found")
    return eval_set


@router.delete("/eval-sets/{eval_set_id}")
async def delete_eval_set(eval_set_id: str, db: Session = Depends(get_db)):
    manager = EvalSetManager(db)
    eval_set = manager.get_eval_set(eval_set_id)
    if not eval_set:
        raise HTTPException(status_code=404, detail="Eval set not found")
    manager.delete_eval_set(eval_set_id)
    return {"message": "Eval set deleted"}


@router.post("/eval-sets/{eval_set_id}/cases")
async def add_case(
    eval_set_id: str,
    config: EvalCaseCreate,
    db: Session = Depends(get_db)
):
    manager = EvalSetManager(db)
    eval_set = manager.get_eval_set(eval_set_id)
    if not eval_set:
        raise HTTPException(status_code=404, detail="Eval set not found")
    return manager.add_case(
        eval_set_id=eval_set_id,
        prompt=config.prompt,
        expected_output=config.expected_output,
        tags=config.tags
    )


@router.get("/eval-sets/{eval_set_id}/cases")
async def get_cases(eval_set_id: str, db: Session = Depends(get_db)):
    manager = EvalSetManager(db)
    eval_set = manager.get_eval_set(eval_set_id)
    if not eval_set:
        raise HTTPException(status_code=404, detail="Eval set not found")
    return manager.get_cases(eval_set_id)


@router.delete("/eval-cases/{case_id}")
async def delete_case(case_id: str, db: Session = Depends(get_db)):
    manager = EvalSetManager(db)
    case = manager.get_case(case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    manager.delete_case(case_id)
    return {"message": "Case deleted"}
```

- [ ] **Step 2: 更新 tests/test_eval_sets.py 添加 API 测试**

```python
# 在文件末尾添加

def test_create_eval_set_api(client):
    response = client.post("/api/eval-sets", json={
        "name": "Code Generation",
        "category": "coding",
        "description": "Test code generation"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Code Generation"


def test_list_eval_sets_api(client):
    client.post("/api/eval-sets", json={
        "name": "Set 1",
        "category": "coding"
    })
    response = client.get("/api/eval-sets")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1


def test_add_case_api(client):
    # 先创建评测集
    create_response = client.post("/api/eval-sets", json={
        "name": "Test Set",
        "category": "test"
    })
    eval_set_id = create_response.json()["id"]
    
    # 添加用例
    response = client.post(f"/api/eval-sets/{eval_set_id}/cases", json={
        "prompt": "Write a hello world program",
        "expected_output": 'print("Hello, World!")',
        "tags": ["python"]
    })
    assert response.status_code == 200
    data = response.json()
    assert data["prompt"] == "Write a hello world program"


def test_get_cases_api(client):
    # 先创建评测集
    create_response = client.post("/api/eval-sets", json={
        "name": "Test Set",
        "category": "test"
    })
    eval_set_id = create_response.json()["id"]
    
    # 添加用例
    client.post(f"/api/eval-sets/{eval_set_id}/cases", json={
        "prompt": "Case 1"
    })
    client.post(f"/api/eval-sets/{eval_set_id}/cases", json={
        "prompt": "Case 2"
    })
    
    # 获取用例
    response = client.get(f"/api/eval-sets/{eval_set_id}/cases")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
```

- [ ] **Step 3: 运行测试**

Run: `cd backend && pytest tests/test_eval_sets.py -v`
Expected: 所有测试通过

- [ ] **Step 4: 提交**

```bash
git add backend/app/routers/eval_sets.py backend/tests/test_eval_sets.py
git commit -m "feat: implement eval set API routes"
```

---

## Task 6: 实现 Compare Engine

**Files:**
- Create: `backend/app/models/history.py`
- Create: `backend/app/services/compare_engine.py`
- Create: `backend/tests/test_compare.py`

- [ ] **Step 1: 创建 models/history.py**

```python
from sqlalchemy import Column, String, JSON, Integer
from app.database import Base


class CompareResult(Base):
    __tablename__ = "compare_results"

    id = Column(String, primary_key=True, index=True)
    case_id = Column(String, nullable=False)
    provider_id = Column(String, nullable=False)
    model = Column(String, nullable=False)
    response = Column(String, nullable=False)
    latency_ms = Column(Integer)
    token_usage = Column(JSON)


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(String, primary_key=True, index=True)
    title = Column(String)
    messages = Column(JSON, default=list)
```

- [ ] **Step 2: 创建 services/compare_engine.py**

```python
import uuid
import time
import asyncio
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.models.provider import Provider
from app.models.eval_set import EvalCase
from app.models.history import CompareResult
from app.services.provider_manager import ProviderManager


class CompareResultResponse(BaseModel):
    case_id: str
    provider_id: str
    model: str
    response: str
    latency_ms: int
    token_usage: dict


class CompareEngine:
    def __init__(self, db: Session):
        self.db = db
        self.provider_manager = ProviderManager(db)

    async def _call_model(
        self,
        provider_id: str,
        model: str,
        prompt: str
    ) -> CompareResultResponse:
        llm = self.provider_manager.get_llm(provider_id, model)
        
        start_time = time.time()
        response = await llm.ainvoke(prompt)
        latency_ms = int((time.time() - start_time) * 1000)
        
        return CompareResultResponse(
            case_id="",
            provider_id=provider_id,
            model=model,
            response=response.content,
            latency_ms=latency_ms,
            token_usage={
                "input_tokens": response.usage_metadata.get("input_tokens", 0),
                "output_tokens": response.usage_metadata.get("output_tokens", 0)
            }
        )

    async def run_compare(
        self,
        case: EvalCase,
        providers: list[tuple[str, str]]  # (provider_id, model)
    ) -> list[CompareResultResponse]:
        tasks = [
            self._call_model(provider_id, model, case.prompt)
            for provider_id, model in providers
        ]
        results = await asyncio.gather(*tasks)
        
        # 保存结果
        for result in results:
            result.case_id = case.id
            db_result = CompareResult(
                id=str(uuid.uuid4()),
                case_id=case.id,
                provider_id=result.provider_id,
                model=result.model,
                response=result.response,
                latency_ms=result.latency_ms,
                token_usage=result.token_usage
            )
            self.db.add(db_result)
        self.db.commit()
        
        return results

    async def run_batch_compare(
        self,
        cases: list[EvalCase],
        providers: list[tuple[str, str]]
    ) -> dict[str, list[CompareResultResponse]]:
        results = {}
        for case in cases:
            case_results = await self.run_compare(case, providers)
            results[case.id] = case_results
        return results

    def get_results(self, case_id: str) -> list[CompareResult]:
        return self.db.query(CompareResult).filter(
            CompareResult.case_id == case_id
        ).all()
```

- [ ] **Step 3: 创建 tests/test_compare.py**

```python
import pytest
from unittest.mock import AsyncMock, patch
from app.services.compare_engine import CompareEngine
from app.services.provider_manager import ProviderManager, ProviderConfig
from app.services.eval_set_manager import EvalSetManager


@pytest.fixture
def setup_data(db_session):
    # 创建 provider
    provider_manager = ProviderManager(db_session)
    provider = provider_manager.add_provider(ProviderConfig(
        name="OpenAI",
        sdk_type="openai",
        base_url="https://api.openai.com/v1",
        api_key="test-key",
        models=["gpt-4"]
    ))
    
    # 创建评测集和用例
    eval_manager = EvalSetManager(db_session)
    eval_set = eval_manager.create_eval_set(name="Test", category="test")
    case = eval_manager.add_case(
        eval_set_id=eval_set.id,
        prompt="What is 2+2?"
    )
    
    return {
        "provider_id": provider.id,
        "case": case
    }


@pytest.mark.asyncio
async def test_run_compare(client, db_session, setup_data):
    engine = CompareEngine(db_session)
    
    # Mock the LLM call
    with patch.object(engine, '_call_model') as mock_call:
        mock_call.return_value = AsyncMock(
            case_id="",
            provider_id=setup_data["provider_id"],
            model="gpt-4",
            response="4",
            latency_ms=100,
            token_usage={"input_tokens": 10, "output_tokens": 5}
        )
        
        results = await engine.run_compare(
            case=setup_data["case"],
            providers=[(setup_data["provider_id"], "gpt-4")]
        )
        
        assert len(results) == 1
        assert results[0].response == "4"
```

- [ ] **Step 4: 运行测试**

Run: `cd backend && pytest tests/test_compare.py -v`
Expected: 所有测试通过

- [ ] **Step 5: 提交**

```bash
git add backend/app/models/history.py backend/app/services/compare_engine.py backend/tests/test_compare.py
git commit -m "feat: implement compare engine"
```

---

## Task 7: 实现 Compare API 路由

**Files:**
- Create: `backend/app/routers/compare.py`
- Update: `backend/tests/test_compare.py`

- [ ] **Step 1: 创建 routers/compare.py**

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.services.compare_engine import CompareEngine
from app.services.eval_set_manager import EvalSetManager

router = APIRouter()


class CompareRequest(BaseModel):
    case_id: str
    providers: list[tuple[str, str]]  # [(provider_id, model), ...]


class BatchCompareRequest(BaseModel):
    case_ids: list[str]
    providers: list[tuple[str, str]]


@router.post("/compare")
async def run_compare(request: CompareRequest, db: Session = Depends(get_db)):
    eval_manager = EvalSetManager(db)
    case = eval_manager.get_case(request.case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    engine = CompareEngine(db)
    results = await engine.run_compare(case, request.providers)
    return results


@router.post("/compare/batch")
async def run_batch_compare(request: BatchCompareRequest, db: Session = Depends(get_db)):
    eval_manager = EvalSetManager(db)
    cases = []
    for case_id in request.case_ids:
        case = eval_manager.get_case(case_id)
        if not case:
            raise HTTPException(status_code=404, detail=f"Case {case_id} not found")
        cases.append(case)
    
    engine = CompareEngine(db)
    results = await engine.run_batch_compare(cases, request.providers)
    return results


@router.get("/compare/results/{case_id}")
async def get_results(case_id: str, db: Session = Depends(get_db)):
    engine = CompareEngine(db)
    return engine.get_results(case_id)
```

- [ ] **Step 2: 更新 tests/test_compare.py 添加 API 测试**

```python
# 在文件末尾添加

def test_run_compare_api(client, setup_data):
    with patch("app.services.compare_engine.CompareEngine._call_model") as mock_call:
        mock_call.return_value = AsyncMock(
            case_id="",
            provider_id=setup_data["provider_id"],
            model="gpt-4",
            response="4",
            latency_ms=100,
            token_usage={"input_tokens": 10, "output_tokens": 5}
        )
        
        response = client.post("/api/compare", json={
            "case_id": setup_data["case"].id,
            "providers": [[setup_data["provider_id"], "gpt-4"]]
        })
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["response"] == "4"


def test_get_results_api(client, setup_data):
    response = client.get(f"/api/compare/results/{setup_data['case'].id}")
    assert response.status_code == 200
```

- [ ] **Step 3: 运行测试**

Run: `cd backend && pytest tests/test_compare.py -v`
Expected: 所有测试通过

- [ ] **Step 4: 提交**

```bash
git add backend/app/routers/compare.py backend/tests/test_compare.py
git commit -m "feat: implement compare API routes"
```

---

## Task 8: 实现 Agent Tools

**Files:**
- Create: `backend/app/tools/__init__.py`
- Create: `backend/app/tools/code_execution.py`
- Create: `backend/app/tools/web_search.py`
- Create: `backend/app/tools/file_operation.py`
- Create: `backend/app/tools/database_query.py`

- [ ] **Step 1: 创建 tools/__init__.py**

```python
from app.tools.code_execution import CodeExecutionTool
from app.tools.web_search import WebSearchTool
from app.tools.file_operation import FileOperationTool
from app.tools.database_query import DatabaseQueryTool

__all__ = [
    "CodeExecutionTool",
    "WebSearchTool",
    "FileOperationTool",
    "DatabaseQueryTool"
]
```

- [ ] **Step 2: 创建 tools/code_execution.py**

```python
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
import subprocess
import sys


class CodeExecutionInput(BaseModel):
    code: str = Field(description="Python code to execute")


class CodeExecutionTool(BaseTool):
    name = "code_execution"
    description = "Execute Python code and return the output"
    args_schema = CodeExecutionInput

    def _run(self, code: str) -> str:
        try:
            result = subprocess.run(
                [sys.executable, "-c", code],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                return result.stdout
            else:
                return f"Error: {result.stderr}"
        except subprocess.TimeoutExpired:
            return "Error: Code execution timed out"
        except Exception as e:
            return f"Error: {str(e)}"
```

- [ ] **Step 3: 创建 tools/web_search.py**

```python
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from app.config import get_settings


class WebSearchInput(BaseModel):
    query: str = Field(description="Search query")


class WebSearchTool(BaseTool):
    name = "web_search"
    description = "Search the web for information"
    args_schema = WebSearchInput

    def _run(self, query: str) -> str:
        try:
            from tavily import TavilyClient
            settings = get_settings()
            if not settings.tavily_api_key:
                return "Error: TAVILY_API_KEY not configured"
            
            client = TavilyClient(api_key=settings.tavily_api_key)
            response = client.search(query, max_results=3)
            
            results = []
            for item in response.get("results", []):
                results.append(f"- {item['title']}: {item['url']}")
            return "\n".join(results) if results else "No results found"
        except ImportError:
            return "Error: tavily-python not installed"
        except Exception as e:
            return f"Error: {str(e)}"
```

- [ ] **Step 4: 创建 tools/file_operation.py**

```python
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Literal
import os


class FileOperationInput(BaseModel):
    action: Literal["read", "write", "list"] = Field(description="Action to perform")
    path: str = Field(description="File path")
    content: str = Field(default="", description="Content to write (for write action)")


class FileOperationTool(BaseTool):
    name = "file_operation"
    description = "Read, write, or list files"
    args_schema = FileOperationInput

    def _run(self, action: str, path: str, content: str = "") -> str:
        try:
            if action == "read":
                with open(path, "r") as f:
                    return f.read()
            elif action == "write":
                with open(path, "w") as f:
                    f.write(content)
                return f"Successfully wrote to {path}"
            elif action == "list":
                if os.path.isdir(path):
                    files = os.listdir(path)
                    return "\n".join(files)
                else:
                    return f"Error: {path} is not a directory"
            else:
                return f"Error: Unknown action {action}"
        except Exception as e:
            return f"Error: {str(e)}"
```

- [ ] **Step 5: 创建 tools/database_query.py**

```python
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from app.database import engine


class DatabaseQueryInput(BaseModel):
    query: str = Field(description="SQL query to execute")


class DatabaseQueryTool(BaseTool):
    name = "database_query"
    description = "Execute SQL queries on the database"
    args_schema = DatabaseQueryInput

    def _run(self, query: str) -> str:
        try:
            from sqlalchemy import text
            with engine.connect() as conn:
                result = conn.execute(text(query))
                if result.returns_rows:
                    rows = result.fetchall()
                    if rows:
                        # 获取列名
                        columns = result.keys()
                        header = ", ".join(columns)
                        rows_str = "\n".join([", ".join(map(str, row)) for row in rows])
                        return f"{header}\n{rows_str}"
                    else:
                        return "No results found"
                else:
                    conn.commit()
                    return f"Query executed successfully. Rows affected: {result.rowcount}"
        except Exception as e:
            return f"Error: {str(e)}"
```

- [ ] **Step 6: 运行测试验证工具导入**

Run: `cd backend && python -c "from app.tools import CodeExecutionTool, WebSearchTool, FileOperationTool, DatabaseQueryTool; print('All tools imported successfully')"`
Expected: 输出 "All tools imported successfully"

- [ ] **Step 7: 提交**

```bash
git add backend/app/tools/
git commit -m "feat: implement agent tools"
```

---

## Task 9: 实现 Agent Engine

**Files:**
- Create: `backend/app/services/agent_engine.py`
- Create: `backend/tests/test_agent.py`

- [ ] **Step 1: 创建 services/agent_engine.py**

```python
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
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
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful assistant with access to tools."),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        
        agent = create_openai_tools_agent(llm, self.tools, prompt)
        return AgentExecutor(agent=agent, tools=self.tools, verbose=True)

    async def chat(
        self,
        provider_id: str,
        model: str,
        message: str,
        history: list[dict] = []
    ) -> str:
        agent = self._create_agent(provider_id, model)
        result = await agent.ainvoke({
            "input": message,
            "chat_history": history
        })
        return result["output"]

    async def chain_call(
        self,
        agents: list[tuple[str, str]],  # [(provider_id, model), ...]
        message: str
    ) -> str:
        """链式调用多个 agent"""
        current_message = message
        for provider_id, model in agents:
            agent = self._create_agent(provider_id, model)
            result = await agent.ainvoke({"input": current_message})
            current_message = result["output"]
        return current_message
```

- [ ] **Step 2: 创建 tests/test_agent.py**

```python
import pytest
from unittest.mock import AsyncMock, patch
from app.services.agent_engine import AgentEngine
from app.services.provider_manager import ProviderManager, ProviderConfig


@pytest.fixture
def setup_data(db_session):
    provider_manager = ProviderManager(db_session)
    provider = provider_manager.add_provider(ProviderConfig(
        name="OpenAI",
        sdk_type="openai",
        base_url="https://api.openai.com/v1",
        api_key="test-key",
        models=["gpt-4"]
    ))
    return {
        "provider_id": provider.id,
        "provider_manager": provider_manager
    }


@pytest.mark.asyncio
async def test_chat(client, db_session, setup_data):
    engine = AgentEngine(setup_data["provider_manager"])
    
    with patch.object(engine, '_create_agent') as mock_create:
        mock_agent = AsyncMock()
        mock_agent.ainvoke.return_value = {"output": "Hello!"}
        mock_create.return_value = mock_agent
        
        response = await engine.chat(
            provider_id=setup_data["provider_id"],
            model="gpt-4",
            message="Hi"
        )
        assert response == "Hello!"


@pytest.mark.asyncio
async def test_chain_call(client, db_session, setup_data):
    engine = AgentEngine(setup_data["provider_manager"])
    
    with patch.object(engine, '_create_agent') as mock_create:
        mock_agent1 = AsyncMock()
        mock_agent1.ainvoke.return_value = {"output": "Step 1 result"}
        
        mock_agent2 = AsyncMock()
        mock_agent2.ainvoke.return_value = {"output": "Final result"}
        
        mock_create.side_effect = [mock_agent1, mock_agent2]
        
        response = await engine.chain_call(
            agents=[
                (setup_data["provider_id"], "gpt-4"),
                (setup_data["provider_id"], "gpt-4")
            ],
            message="Start"
        )
        assert response == "Final result"
```

- [ ] **Step 3: 运行测试**

Run: `cd backend && pytest tests/test_agent.py -v`
Expected: 所有测试通过

- [ ] **Step 4: 提交**

```bash
git add backend/app/services/agent_engine.py backend/tests/test_agent.py
git commit -m "feat: implement agent engine"
```

---

## Task 10: 实现 Agent API 路由

**Files:**
- Create: `backend/app/routers/agent.py`
- Update: `backend/tests/test_agent.py`

- [ ] **Step 1: 创建 routers/agent.py**

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.services.agent_engine import AgentEngine
from app.services.provider_manager import ProviderManager

router = APIRouter()


class ChatRequest(BaseModel):
    provider_id: str
    model: str
    message: str
    history: list[dict] = []


class ChainRequest(BaseModel):
    agents: list[tuple[str, str]]  # [(provider_id, model), ...]
    message: str


@router.post("/agent/chat")
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    provider_manager = ProviderManager(db)
    engine = AgentEngine(provider_manager)
    
    try:
        response = await engine.chat(
            provider_id=request.provider_id,
            model=request.model,
            message=request.message,
            history=request.history
        )
        return {"response": response}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/agent/chain")
async def chain_call(request: ChainRequest, db: Session = Depends(get_db)):
    provider_manager = ProviderManager(db)
    engine = AgentEngine(provider_manager)
    
    try:
        response = await engine.chain_call(
            agents=request.agents,
            message=request.message
        )
        return {"response": response}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
```

- [ ] **Step 2: 更新 tests/test_agent.py 添加 API 测试**

```python
# 在文件末尾添加

def test_chat_api(client, setup_data):
    with patch("app.services.agent_engine.AgentEngine.chat") as mock_chat:
        mock_chat.return_value = "Hello!"
        
        response = client.post("/api/agent/chat", json={
            "provider_id": setup_data["provider_id"],
            "model": "gpt-4",
            "message": "Hi"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["response"] == "Hello!"


def test_chain_api(client, setup_data):
    with patch("app.services.agent_engine.AgentEngine.chain_call") as mock_chain:
        mock_chain.return_value = "Final result"
        
        response = client.post("/api/agent/chain", json={
            "agents": [[setup_data["provider_id"], "gpt-4"]],
            "message": "Start"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["response"] == "Final result"
```

- [ ] **Step 3: 运行测试**

Run: `cd backend && pytest tests/test_agent.py -v`
Expected: 所有测试通过

- [ ] **Step 4: 提交**

```bash
git add backend/app/routers/agent.py backend/tests/test_agent.py
git commit -m "feat: implement agent API routes"
```

---

## Task 11: 实现 History Manager

**Files:**
- Create: `backend/app/services/history_manager.py`
- Update: `backend/app/routers/agent.py`

- [ ] **Step 1: 创建 services/history_manager.py**

```python
import uuid
from sqlalchemy.orm import Session
from app.models.history import Conversation


class HistoryManager:
    def __init__(self, db: Session):
        self.db = db

    def save_conversation(self, title: str, messages: list[dict]) -> Conversation:
        conversation = Conversation(
            id=str(uuid.uuid4()),
            title=title,
            messages=messages
        )
        self.db.add(conversation)
        self.db.commit()
        self.db.refresh(conversation)
        return conversation

    def get_conversation(self, conversation_id: str) -> Conversation | None:
        return self.db.query(Conversation).filter(
            Conversation.id == conversation_id
        ).first()

    def list_conversations(self, limit: int = 50) -> list[Conversation]:
        return self.db.query(Conversation).order_by(
            Conversation.id.desc()
        ).limit(limit).all()

    def delete_conversation(self, conversation_id: str) -> None:
        conversation = self.get_conversation(conversation_id)
        if conversation:
            self.db.delete(conversation)
            self.db.commit()
```

- [ ] **Step 2: 更新 routers/agent.py 添加历史 API**

```python
# 在文件末尾添加

class SaveConversationRequest(BaseModel):
    title: str
    messages: list[dict]


@router.post("/agent/history")
async def save_history(request: SaveConversationRequest, db: Session = Depends(get_db)):
    from app.services.history_manager import HistoryManager
    manager = HistoryManager(db)
    return manager.save_conversation(title=request.title, messages=request.messages)


@router.get("/agent/history")
async def list_history(limit: int = 50, db: Session = Depends(get_db)):
    from app.services.history_manager import HistoryManager
    manager = HistoryManager(db)
    return manager.list_conversations(limit=limit)


@router.get("/agent/history/{conversation_id}")
async def get_history(conversation_id: str, db: Session = Depends(get_db)):
    from app.services.history_manager import HistoryManager
    manager = HistoryManager(db)
    conversation = manager.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation


@router.delete("/agent/history/{conversation_id}")
async def delete_history(conversation_id: str, db: Session = Depends(get_db)):
    from app.services.history_manager import HistoryManager
    manager = HistoryManager(db)
    conversation = manager.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    manager.delete_conversation(conversation_id)
    return {"message": "Conversation deleted"}
```

- [ ] **Step 3: 运行测试**

Run: `cd backend && pytest tests/test_agent.py -v`
Expected: 所有测试通过

- [ ] **Step 4: 提交**

```bash
git add backend/app/services/history_manager.py backend/app/routers/agent.py
git commit -m "feat: implement history manager"
```

---

## Task 12: 初始化前端项目

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/tsconfig.json`
- Create: `frontend/vite.config.ts`
- Create: `frontend/tailwind.config.js`
- Create: `frontend/index.html`
- Create: `frontend/src/main.tsx`
- Create: `frontend/src/App.tsx`
- Create: `frontend/src/types/index.ts`
- Create: `frontend/src/services/api.ts`

- [ ] **Step 1: 创建 package.json**

```json
{
  "name": "model-compare-frontend",
  "private": true,
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.22.0",
    "axios": "^1.6.7"
  },
  "devDependencies": {
    "@types/react": "^18.2.55",
    "@types/react-dom": "^18.2.19",
    "@vitejs/plugin-react": "^4.2.1",
    "autoprefixer": "^10.4.17",
    "postcss": "^8.4.35",
    "tailwindcss": "^3.4.1",
    "typescript": "^5.3.3",
    "vite": "^5.1.0"
  }
}
```

- [ ] **Step 2: 创建 tsconfig.json**

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
```

- [ ] **Step 3: 创建 vite.config.ts**

```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
```

- [ ] **Step 4: 创建 tailwind.config.js**

```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
```

- [ ] **Step 5: 创建 index.html**

```html
<!DOCTYPE html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <link rel="icon" type="image/svg+xml" href="/vite.svg" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Model Compare</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

- [ ] **Step 6: 创建 src/main.tsx**

```typescript
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
```

- [ ] **Step 7: 创建 src/App.tsx**

```typescript
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Home from './pages/Home'
import Config from './pages/Config'
import EvalSets from './pages/EvalSets'
import Compare from './pages/Compare'
import Agent from './pages/Agent'
import History from './pages/History'

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/config" element={<Config />} />
          <Route path="/eval-sets" element={<EvalSets />} />
          <Route path="/compare" element={<Compare />} />
          <Route path="/agent" element={<Agent />} />
          <Route path="/history" element={<History />} />
        </Routes>
      </Layout>
    </Router>
  )
}

export default App
```

- [ ] **Step 8: 创建 src/types/index.ts**

```typescript
export interface Provider {
  id: string
  name: string
  sdk_type: 'openai' | 'anthropic'
  base_url: string
  api_key: string
  models: string[]
}

export interface EvalSet {
  id: string
  name: string
  description: string
  category: string
}

export interface EvalCase {
  id: string
  eval_set_id: string
  prompt: string
  expected_output: string | null
  tags: string[]
}

export interface CompareResult {
  case_id: string
  provider_id: string
  model: string
  response: string
  latency_ms: number
  token_usage: {
    input_tokens: number
    output_tokens: number
  }
}
```

- [ ] **Step 9: 创建 src/services/api.ts**

```typescript
import axios from 'axios'
import { Provider, EvalSet, EvalCase, CompareResult } from '../types'

const api = axios.create({
  baseURL: '/api'
})

// Provider API
export const providerApi = {
  list: () => api.get<Provider[]>('/providers'),
  get: (id: string) => api.get<Provider>(`/providers/${id}`),
  create: (data: Omit<Provider, 'id'>) => api.post<Provider>('/providers', data),
  update: (id: string, data: Omit<Provider, 'id'>) => api.put<Provider>(`/providers/${id}`, data),
  delete: (id: string) => api.delete(`/providers/${id}`)
}

// EvalSet API
export const evalSetApi = {
  list: (category?: string) => api.get<EvalSet[]>('/eval-sets', { params: { category } }),
  get: (id: string) => api.get<EvalSet>(`/eval-sets/${id}`),
  create: (data: Omit<EvalSet, 'id'>) => api.post<EvalSet>('/eval-sets', data),
  delete: (id: string) => api.delete(`/eval-sets/${id}`),
  
  // Cases
  listCases: (evalSetId: string) => api.get<EvalCase[]>(`/eval-sets/${evalSetId}/cases`),
  createCase: (evalSetId: string, data: Omit<EvalCase, 'id' | 'eval_set_id'>) => 
    api.post<EvalCase>(`/eval-sets/${evalSetId}/cases`, data),
  deleteCase: (caseId: string) => api.delete(`/eval-cases/${caseId}`)
}

// Compare API
export const compareApi = {
  run: (caseId: string, providers: [string, string][]) => 
    api.post<CompareResult[]>('/compare', { case_id: caseId, providers }),
  getResults: (caseId: string) => api.get<CompareResult[]>(`/compare/results/${caseId}`)
}

// Agent API
export const agentApi = {
  chat: (providerId: string, model: string, message: string, history?: any[]) =>
    api.post<{ response: string }>('/agent/chat', { provider_id: providerId, model, message, history }),
  chain: (agents: [string, string][], message: string) =>
    api.post<{ response: string }>('/agent/chain', { agents, message }),
  saveConversation: (title: string, messages: any[]) =>
    api.post<any>('/agent/history', { title, messages }),
  getHistory: (limit?: number) =>
    api.get<any[]>('/agent/history', { params: { limit } }),
  getConversation: (id: string) =>
    api.get<any>(`/agent/history/${id}`),
  deleteHistory: (id: string) =>
    api.delete(`/agent/history/${id}`)
}
```

- [ ] **Step 10: 安装依赖**

Run: `cd frontend && npm install`
Expected: 成功安装所有依赖

- [ ] **Step 11: 提交**

```bash
git add frontend/
git commit -m "feat: initialize frontend project"
```

---

## Task 13: 实现前端布局和页面

**Files:**
- Create: `frontend/src/components/Layout.tsx`
- Create: `frontend/src/pages/Home.tsx`
- Create: `frontend/src/pages/Config.tsx`
- Create: `frontend/src/pages/EvalSets.tsx`
- Create: `frontend/src/pages/Compare.tsx`
- Create: `frontend/src/pages/Agent.tsx`
- Create: `frontend/src/pages/History.tsx`
- Create: `frontend/src/index.css`

- [ ] **Step 1: 创建 src/index.css**

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

body {
  @apply bg-gray-50 min-h-screen;
}
```

- [ ] **Step 2: 创建 src/components/Layout.tsx**

```tsx
import { Link, useLocation } from 'react-router-dom'

const navigation = [
  { name: '首页', href: '/' },
  { name: '配置', href: '/config' },
  { name: '评测集', href: '/eval-sets' },
  { name: '对比', href: '/compare' },
  { name: 'Agent', href: '/agent' },
  { name: '历史', href: '/history' },
]

export default function Layout({ children }: { children: React.ReactNode }) {
  const location = useLocation()

  return (
    <div className="min-h-screen">
      <nav className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4">
          <div className="flex h-16 items-center justify-between">
            <div className="flex items-center">
              <Link to="/" className="text-xl font-bold text-indigo-600">
                Model Compare
              </Link>
            </div>
            <div className="flex space-x-4">
              {navigation.map((item) => (
                <Link
                  key={item.href}
                  to={item.href}
                  className={`px-3 py-2 rounded-md text-sm font-medium ${
                    location.pathname === item.href
                      ? 'bg-indigo-100 text-indigo-700'
                      : 'text-gray-500 hover:text-gray-700'
                  }`}
                >
                  {item.name}
                </Link>
              ))}
            </div>
          </div>
        </div>
      </nav>
      <main className="max-w-7xl mx-auto py-6 px-4">
        {children}
      </main>
    </div>
  )
}
```

- [ ] **Step 3: 创建 src/pages/Home.tsx**

```tsx
export default function Home() {
  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Model Compare</h1>
      <p className="text-gray-600">
        欢迎使用 Model Compare，一个 AI 模型对比工具。
      </p>
      <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="font-medium">配置 Provider</h3>
          <p className="text-sm text-gray-500 mt-2">添加和管理 AI Provider</p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="font-medium">管理评测集</h3>
          <p className="text-sm text-gray-500 mt-2">创建和管理评测用例</p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="font-medium">执行对比</h3>
          <p className="text-sm text-gray-500 mt-2">并排对比不同模型</p>
        </div>
      </div>
    </div>
  )
}
```

- [ ] **Step 4: 创建 src/pages/Config.tsx**

```tsx
import { useState, useEffect } from 'react'
import { providerApi } from '../services/api'
import { Provider } from '../types'

export default function Config() {
  const [providers, setProviders] = useState<Provider[]>([])
  const [form, setForm] = useState({
    name: '',
    sdk_type: 'openai' as 'openai' | 'anthropic',
    base_url: '',
    api_key: '',
    models: [] as string[]
  })
  const [modelInput, setModelInput] = useState('')

  useEffect(() => {
    loadProviders()
  }, [])

  const loadProviders = async () => {
    const response = await providerApi.list()
    setProviders(response.data)
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    await providerApi.create(form)
    setForm({ name: '', sdk_type: 'openai', base_url: '', api_key: '', models: [] })
    loadProviders()
  }

  const handleDelete = async (id: string) => {
    await providerApi.delete(id)
    loadProviders()
  }

  const addModel = () => {
    if (modelInput.trim()) {
      setForm({ ...form, models: [...form.models, modelInput.trim()] })
      setModelInput('')
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Provider 配置</h1>
      
      <form onSubmit={handleSubmit} className="bg-white p-6 rounded-lg shadow mb-6">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">名称</label>
            <input
              type="text"
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">SDK 类型</label>
            <select
              value={form.sdk_type}
              onChange={(e) => setForm({ ...form, sdk_type: e.target.value as 'openai' | 'anthropic' })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
            >
              <option value="openai">OpenAI</option>
              <option value="anthropic">Anthropic</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Base URL</label>
            <input
              type="text"
              value={form.base_url}
              onChange={(e) => setForm({ ...form, base_url: e.target.value })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">API Key</label>
            <input
              type="password"
              value={form.api_key}
              onChange={(e) => setForm({ ...form, api_key: e.target.value })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
              required
            />
          </div>
        </div>
        
        <div className="mt-4">
          <label className="block text-sm font-medium text-gray-700">模型</label>
          <div className="flex gap-2 mt-1">
            <input
              type="text"
              value={modelInput}
              onChange={(e) => setModelInput(e.target.value)}
              className="flex-1 rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
              placeholder="输入模型名称"
            />
            <button
              type="button"
              onClick={addModel}
              className="px-4 py-2 bg-gray-200 rounded-md hover:bg-gray-300"
            >
              添加
            </button>
          </div>
          <div className="flex flex-wrap gap-2 mt-2">
            {form.models.map((model, index) => (
              <span
                key={index}
                className="px-2 py-1 bg-indigo-100 text-indigo-700 rounded-md text-sm"
              >
                {model}
                <button
                  type="button"
                  onClick={() => setForm({ ...form, models: form.models.filter((_, i) => i !== index) })}
                  className="ml-1 text-indigo-500 hover:text-indigo-700"
                >
                  ×
                </button>
              </span>
            ))}
          </div>
        </div>
        
        <button
          type="submit"
          className="mt-4 px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700"
        >
          添加 Provider
        </button>
      </form>
      
      <div className="bg-white rounded-lg shadow">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">名称</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">SDK</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Base URL</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">模型</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">操作</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {providers.map((provider) => (
              <tr key={provider.id}>
                <td className="px-6 py-4 whitespace-nowrap">{provider.name}</td>
                <td className="px-6 py-4 whitespace-nowrap">{provider.sdk_type}</td>
                <td className="px-6 py-4 whitespace-nowrap">{provider.base_url}</td>
                <td className="px-6 py-4">{provider.models.join(', ')}</td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <button
                    onClick={() => handleDelete(provider.id)}
                    className="text-red-600 hover:text-red-900"
                  >
                    删除
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
```

- [ ] **Step 5: 创建 src/pages/EvalSets.tsx**

```tsx
import { useState, useEffect } from 'react'
import { evalSetApi } from '../services/api'
import { EvalSet, EvalCase } from '../types'

export default function EvalSets() {
  const [evalSets, setEvalSets] = useState<EvalSet[]>([])
  const [selectedSet, setSelectedSet] = useState<string | null>(null)
  const [cases, setCases] = useState<EvalCase[]>([])
  const [form, setForm] = useState({ name: '', category: '', description: '' })
  const [caseForm, setCaseForm] = useState({ prompt: '', expected_output: '', tags: '' })

  useEffect(() => {
    loadEvalSets()
  }, [])

  useEffect(() => {
    if (selectedSet) {
      loadCases(selectedSet)
    }
  }, [selectedSet])

  const loadEvalSets = async () => {
    const response = await evalSetApi.list()
    setEvalSets(response.data)
  }

  const loadCases = async (evalSetId: string) => {
    const response = await evalSetApi.listCases(evalSetId)
    setCases(response.data)
  }

  const handleCreateSet = async (e: React.FormEvent) => {
    e.preventDefault()
    await evalSetApi.create(form)
    setForm({ name: '', category: '', description: '' })
    loadEvalSets()
  }

  const handleCreateCase = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!selectedSet) return
    await evalSetApi.createCase(selectedSet, {
      prompt: caseForm.prompt,
      expected_output: caseForm.expected_output || null,
      tags: caseForm.tags.split(',').map(t => t.trim()).filter(Boolean)
    })
    setCaseForm({ prompt: '', expected_output: '', tags: '' })
    loadCases(selectedSet)
  }

  const handleDeleteSet = async (id: string) => {
    await evalSetApi.delete(id)
    if (selectedSet === id) {
      setSelectedSet(null)
      setCases([])
    }
    loadEvalSets()
  }

  const handleDeleteCase = async (caseId: string) => {
    await evalSetApi.deleteCase(caseId)
    if (selectedSet) {
      loadCases(selectedSet)
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">评测集管理</h1>
      
      <form onSubmit={handleCreateSet} className="bg-white p-6 rounded-lg shadow mb-6">
        <h2 className="text-lg font-medium mb-4">创建评测集</h2>
        <div className="grid grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">名称</label>
            <input
              type="text"
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">分类</label>
            <input
              type="text"
              value={form.category}
              onChange={(e) => setForm({ ...form, category: e.target.value })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">描述</label>
            <input
              type="text"
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
            />
          </div>
        </div>
        <button
          type="submit"
          className="mt-4 px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700"
        >
          创建
        </button>
      </form>
      
      <div className="grid grid-cols-3 gap-6">
        <div className="col-span-1">
          <div className="bg-white rounded-lg shadow">
            <div className="p-4 border-b">
              <h2 className="font-medium">评测集列表</h2>
            </div>
            <ul className="divide-y divide-gray-200">
              {evalSets.map((set) => (
                <li
                  key={set.id}
                  className={`p-4 cursor-pointer hover:bg-gray-50 ${
                    selectedSet === set.id ? 'bg-indigo-50' : ''
                  }`}
                  onClick={() => setSelectedSet(set.id)}
                >
                  <div className="flex justify-between items-center">
                    <div>
                      <p className="font-medium">{set.name}</p>
                      <p className="text-sm text-gray-500">{set.category}</p>
                    </div>
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        handleDeleteSet(set.id)
                      }}
                      className="text-red-600 hover:text-red-900 text-sm"
                    >
                      删除
                    </button>
                  </div>
                </li>
              ))}
            </ul>
          </div>
        </div>
        
        <div className="col-span-2">
          {selectedSet ? (
            <div className="bg-white rounded-lg shadow">
              <div className="p-4 border-b">
                <h2 className="font-medium">评测用例</h2>
              </div>
              
              <form onSubmit={handleCreateCase} className="p-4 border-b">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Prompt</label>
                    <textarea
                      value={caseForm.prompt}
                      onChange={(e) => setCaseForm({ ...caseForm, prompt: e.target.value })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
                      rows={3}
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">期望输出（可选）</label>
                    <textarea
                      value={caseForm.expected_output}
                      onChange={(e) => setCaseForm({ ...caseForm, expected_output: e.target.value })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
                      rows={3}
                    />
                    <label className="block text-sm font-medium text-gray-700 mt-2">标签（逗号分隔）</label>
                    <input
                      type="text"
                      value={caseForm.tags}
                      onChange={(e) => setCaseForm({ ...caseForm, tags: e.target.value })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
                    />
                  </div>
                </div>
                <button
                  type="submit"
                  className="mt-4 px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700"
                >
                  添加用例
                </button>
              </form>
              
              <ul className="divide-y divide-gray-200">
                {cases.map((c) => (
                  <li key={c.id} className="p-4">
                    <div className="flex justify-between">
                      <div>
                        <p className="font-medium">{c.prompt}</p>
                        {c.expected_output && (
                          <p className="text-sm text-gray-500 mt-1">
                            期望: {c.expected_output}
                          </p>
                        )}
                        {c.tags.length > 0 && (
                          <div className="flex gap-1 mt-2">
                            {c.tags.map((tag) => (
                              <span
                                key={tag}
                                className="px-2 py-1 bg-gray-100 text-gray-700 rounded-md text-xs"
                              >
                                {tag}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                      <button
                        onClick={() => handleDeleteCase(c.id)}
                        className="text-red-600 hover:text-red-900 text-sm"
                      >
                        删除
                      </button>
                    </div>
                  </li>
                ))}
              </ul>
            </div>
          ) : (
            <div className="bg-white rounded-lg shadow p-8 text-center text-gray-500">
              请选择一个评测集
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
```

- [ ] **Step 6: 创建 src/pages/Compare.tsx**

```tsx
import { useState, useEffect } from 'react'
import { providerApi, evalSetApi, compareApi } from '../services/api'
import { Provider, EvalSet, EvalCase, CompareResult } from '../types'

export default function Compare() {
  const [providers, setProviders] = useState<Provider[]>([])
  const [evalSets, setEvalSets] = useState<EvalSet[]>([])
  const [cases, setCases] = useState<EvalCase[]>([])
  const [selectedProviders, setSelectedProviders] = useState<[string, string][]>([])
  const [selectedCase, setSelectedCase] = useState<string | null>(null)
  const [results, setResults] = useState<CompareResult[]>([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    loadData()
  }, [])

  useEffect(() => {
    if (selectedCase) {
      loadResults(selectedCase)
    }
  }, [selectedCase])

  const loadData = async () => {
    const [providersRes, evalSetsRes] = await Promise.all([
      providerApi.list(),
      evalSetApi.list()
    ])
    setProviders(providersRes.data)
    setEvalSets(evalSetsRes.data)
  }

  const loadCases = async (evalSetId: string) => {
    const response = await evalSetApi.listCases(evalSetId)
    setCases(response.data)
  }

  const loadResults = async (caseId: string) => {
    const response = await compareApi.getResults(caseId)
    setResults(response.data)
  }

  const toggleProvider = (providerId: string, model: string) => {
    const key = `${providerId}:${model}`
    const exists = selectedProviders.find(([pid, m]) => `${pid}:${m}` === key)
    if (exists) {
      setSelectedProviders(selectedProviders.filter(([pid, m]) => `${pid}:${m}` !== key))
    } else {
      setSelectedProviders([...selectedProviders, [providerId, model]])
    }
  }

  const handleCompare = async () => {
    if (!selectedCase || selectedProviders.length === 0) return
    setLoading(true)
    try {
      const response = await compareApi.run(selectedCase, selectedProviders)
      setResults(response.data)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">模型对比</h1>
      
      <div className="grid grid-cols-4 gap-6">
        <div className="col-span-1">
          <div className="bg-white rounded-lg shadow p-4">
            <h2 className="font-medium mb-4">选择 Provider 和模型</h2>
            {providers.map((provider) => (
              <div key={provider.id} className="mb-4">
                <p className="font-medium text-sm">{provider.name}</p>
                {provider.models.map((model) => (
                  <label key={model} className="flex items-center mt-2">
                    <input
                      type="checkbox"
                      checked={selectedProviders.some(
                        ([pid, m]) => pid === provider.id && m === model
                      )}
                      onChange={() => toggleProvider(provider.id, model)}
                      className="rounded border-gray-300 text-indigo-600 focus:ring-indigo-500"
                    />
                    <span className="ml-2 text-sm">{model}</span>
                  </label>
                ))}
              </div>
            ))}
          </div>
        </div>
        
        <div className="col-span-1">
          <div className="bg-white rounded-lg shadow p-4">
            <h2 className="font-medium mb-4">选择评测集</h2>
            <select
              onChange={(e) => loadCases(e.target.value)}
              className="w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
            >
              <option value="">请选择</option>
              {evalSets.map((set) => (
                <option key={set.id} value={set.id}>{set.name}</option>
              ))}
            </select>
            
            <div className="mt-4">
              <h3 className="font-medium text-sm mb-2">评测用例</h3>
              <ul className="divide-y divide-gray-200">
                {cases.map((c) => (
                  <li
                    key={c.id}
                    className={`py-2 cursor-pointer hover:bg-gray-50 ${
                      selectedCase === c.id ? 'bg-indigo-50' : ''
                    }`}
                    onClick={() => setSelectedCase(c.id)}
                  >
                    <p className="text-sm">{c.prompt}</p>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
        
        <div className="col-span-2">
          <div className="bg-white rounded-lg shadow p-4">
            <div className="flex justify-between items-center mb-4">
              <h2 className="font-medium">对比结果</h2>
              <button
                onClick={handleCompare}
                disabled={loading || !selectedCase || selectedProviders.length === 0}
                className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 disabled:bg-gray-400"
              >
                {loading ? '对比中...' : '执行对比'}
              </button>
            </div>
            
            {results.length > 0 ? (
              <div className="grid grid-cols-2 gap-4">
                {results.map((result, index) => (
                  <div key={index} className="border rounded-lg p-4">
                    <div className="flex justify-between items-center mb-2">
                      <span className="font-medium text-sm">
                        {providers.find(p => p.id === result.provider_id)?.name} - {result.model}
                      </span>
                      <span className="text-sm text-gray-500">
                        {result.latency_ms}ms
                      </span>
                    </div>
                    <p className="text-sm whitespace-pre-wrap">{result.response}</p>
                    <div className="mt-2 text-xs text-gray-500">
                      Token: {result.token_usage.input_tokens} in / {result.token_usage.output_tokens} out
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center text-gray-500 py-8">
                {selectedCase ? '点击"执行对比"开始' : '请先选择评测用例'}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
```

- [ ] **Step 7: 创建 src/pages/Agent.tsx**

```tsx
import { useState, useEffect } from 'react'
import { providerApi, agentApi } from '../services/api'
import { Provider } from '../types'

interface Message {
  role: 'user' | 'assistant'
  content: string
}

export default function Agent() {
  const [providers, setProviders] = useState<Provider[]>([])
  const [selectedProvider, setSelectedProvider] = useState('')
  const [selectedModel, setSelectedModel] = useState('')
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    loadProviders()
  }, [])

  const loadProviders = async () => {
    const response = await providerApi.list()
    setProviders(response.data)
  }

  const selectedProviderData = providers.find(p => p.id === selectedProvider)

  const handleSend = async () => {
    if (!input.trim() || !selectedProvider || !selectedModel) return

    const userMessage: Message = { role: 'user', content: input }
    const newMessages = [...messages, userMessage]
    setMessages(newMessages)
    setInput('')
    setLoading(true)

    try {
      const response = await agentApi.chat(
        selectedProvider,
        selectedModel,
        input,
        messages
      )
      const assistantMessage: Message = { role: 'assistant', content: response.data.response }
      const finalMessages = [...newMessages, assistantMessage]
      setMessages(finalMessages)

      // 保存对话历史
      if (finalMessages.length === 2) {
        // 第一轮对话时创建新对话
        const title = input.slice(0, 50) + (input.length > 50 ? '...' : '')
        await agentApi.saveConversation(title, finalMessages)
      }
    } finally {
      setLoading(false)
    }
  }

  const handleChainCall = async () => {
    if (!input.trim() || selectedProviders.length < 2) return
    
    const userMessage: Message = { role: 'user', content: input }
    setMessages([...messages, userMessage])
    setInput('')
    setLoading(true)
    
    try {
      // 使用所有选中的 provider 进行链式调用
      const agents: [string, string][] = selectedProviders.map(p => [p.id, p.models[0]])
      const response = await agentApi.chain(agents, input)
      const assistantMessage: Message = { role: 'assistant', content: response.data.response }
      setMessages(prev => [...prev, assistantMessage])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Agent 对话</h1>
      
      <div className="grid grid-cols-4 gap-6">
        <div className="col-span-1">
          <div className="bg-white rounded-lg shadow p-4">
            <h2 className="font-medium mb-4">选择模型</h2>
            
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700">Provider</label>
              <select
                value={selectedProvider}
                onChange={(e) => {
                  setSelectedProvider(e.target.value)
                  setSelectedModel('')
                }}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
              >
                <option value="">请选择</option>
                {providers.map((p) => (
                  <option key={p.id} value={p.id}>{p.name}</option>
                ))}
              </select>
            </div>
            
            {selectedProviderData && (
              <div>
                <label className="block text-sm font-medium text-gray-700">模型</label>
                <select
                  value={selectedModel}
                  onChange={(e) => setSelectedModel(e.target.value)}
                  className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
                >
                  <option value="">请选择</option>
                  {selectedProviderData.models.map((m) => (
                    <option key={m} value={m}>{m}</option>
                  ))}
                </select>
              </div>
            )}
          </div>
        </div>
        
        <div className="col-span-3">
          <div className="bg-white rounded-lg shadow flex flex-col h-[600px]">
            <div className="p-4 border-b">
              <h2 className="font-medium">对话</h2>
            </div>
            
            <div className="flex-1 overflow-y-auto p-4">
              {messages.map((msg, index) => (
                <div
                  key={index}
                  className={`mb-4 ${msg.role === 'user' ? 'text-right' : 'text-left'}`}
                >
                  <div
                    className={`inline-block p-3 rounded-lg ${
                      msg.role === 'user'
                        ? 'bg-indigo-600 text-white'
                        : 'bg-gray-100 text-gray-900'
                    }`}
                  >
                    <p className="whitespace-pre-wrap">{msg.content}</p>
                  </div>
                </div>
              ))}
              {loading && (
                <div className="text-center text-gray-500">
                  思考中...
                </div>
              )}
            </div>
            
            <div className="p-4 border-t">
              <div className="flex gap-2">
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && handleSend()}
                  placeholder="输入消息..."
                  className="flex-1 rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
                  disabled={!selectedProvider || !selectedModel}
                />
                <button
                  onClick={handleSend}
                  disabled={loading || !selectedProvider || !selectedModel}
                  className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 disabled:bg-gray-400"
                >
                  发送
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
```

- [ ] **Step 8: 创建 src/pages/History.tsx**

```tsx
import { useState, useEffect } from 'react'
import { agentApi } from '../services/api'

interface Conversation {
  id: string
  title: string
  messages: any[]
}

export default function History() {
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [selected, setSelected] = useState<Conversation | null>(null)

  useEffect(() => {
    loadHistory()
  }, [])

  const loadHistory = async () => {
    try {
      const response = await agentApi.getHistory()
      setConversations(response.data)
    } catch (error) {
      console.error('Failed to load history:', error)
    }
  }

  const handleDelete = async (id: string) => {
    try {
      await agentApi.deleteHistory(id)
      if (selected?.id === id) {
        setSelected(null)
      }
      loadHistory()
    } catch (error) {
      console.error('Failed to delete conversation:', error)
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">历史记录</h1>
      
      <div className="grid grid-cols-3 gap-6">
        <div className="col-span-1">
          <div className="bg-white rounded-lg shadow">
            <div className="p-4 border-b">
              <h2 className="font-medium">对话列表</h2>
            </div>
            <ul className="divide-y divide-gray-200">
              {conversations.map((conv) => (
                <li
                  key={conv.id}
                  className={`p-4 cursor-pointer hover:bg-gray-50 ${
                    selected?.id === conv.id ? 'bg-indigo-50' : ''
                  }`}
                  onClick={() => setSelected(conv)}
                >
                  <div className="flex justify-between items-center">
                    <p className="font-medium">{conv.title || '未命名对话'}</p>
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        handleDelete(conv.id)
                      }}
                      className="text-red-600 hover:text-red-900 text-sm"
                    >
                      删除
                    </button>
                  </div>
                </li>
              ))}
              {conversations.length === 0 && (
                <li className="p-4 text-gray-500">暂无历史记录</li>
              )}
            </ul>
          </div>
        </div>
        
        <div className="col-span-2">
          {selected ? (
            <div className="bg-white rounded-lg shadow">
              <div className="p-4 border-b">
                <h2 className="font-medium">{selected.title || '未命名对话'}</h2>
              </div>
              <div className="p-4 max-h-[600px] overflow-y-auto">
                {selected.messages.map((msg: any, index: number) => (
                  <div
                    key={index}
                    className={`mb-4 ${msg.role === 'user' ? 'text-right' : 'text-left'}`}
                  >
                    <div
                      className={`inline-block p-3 rounded-lg ${
                        msg.role === 'user'
                          ? 'bg-indigo-600 text-white'
                          : 'bg-gray-100 text-gray-900'
                      }`}
                    >
                      <p className="whitespace-pre-wrap">{msg.content}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div className="bg-white rounded-lg shadow p-8 text-center text-gray-500">
              选择一个对话查看详情
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
```

- [ ] **Step 9: 运行前端开发服务器**

Run: `cd frontend && npm run dev`
Expected: 前端服务器启动在 http://localhost:5173

- [ ] **Step 10: 提交**

```bash
git add frontend/src/
git commit -m "feat: implement frontend pages"
```

---

## Task 14: 集成测试和文档

**Files:**
- Create: `README.md`
- Create: `backend/.env.example`

- [ ] **Step 1: 创建 backend/.env.example**

```bash
# 数据库
DATABASE_URL=sqlite:///./model_compare.db

# Tavily 搜索 API（可选）
TAVILY_API_KEY=your_tavily_api_key
```

- [ ] **Step 2: 创建 README.md**

```markdown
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
pip install -e ".[dev]"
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
```

- [ ] **Step 3: 运行所有后端测试**

Run: `cd backend && pytest -v`
Expected: 所有测试通过

- [ ] **Step 4: 提交**

```bash
git add README.md backend/.env.example
git commit -m "docs: add README and env example"
```

---

## 完成

所有任务完成后，项目应该可以正常运行：

1. 后端：`cd backend && uvicorn app.main:app --reload --port 8000`
2. 前端：`cd frontend && npm run dev`
3. 访问 http://localhost:5173 开始使用

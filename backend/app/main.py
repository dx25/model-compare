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

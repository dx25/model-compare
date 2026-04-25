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
    agents: list[tuple[str, str]]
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

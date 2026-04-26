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
    from app.main import mcp_manager
    provider_manager = ProviderManager(db)
    engine = AgentEngine(provider_manager, mcp_manager=mcp_manager)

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
    from app.main import mcp_manager
    provider_manager = ProviderManager(db)
    engine = AgentEngine(provider_manager, mcp_manager=mcp_manager)

    try:
        response = await engine.chain_call(
            agents=request.agents,
            message=request.message
        )
        return {"response": response}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


class SaveConversationRequest(BaseModel):
    title: str
    messages: list[dict]


@router.post("/agent/history")
def save_history(request: SaveConversationRequest, db: Session = Depends(get_db)):
    from app.services.history_manager import HistoryManager
    manager = HistoryManager(db)
    return manager.save_conversation(title=request.title, messages=request.messages)


@router.get("/agent/history")
def list_history(limit: int = 50, db: Session = Depends(get_db)):
    from app.services.history_manager import HistoryManager
    manager = HistoryManager(db)
    return manager.list_conversations(limit=limit)


@router.get("/agent/history/{conversation_id}")
def get_history(conversation_id: str, db: Session = Depends(get_db)):
    from app.services.history_manager import HistoryManager
    manager = HistoryManager(db)
    conversation = manager.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation


@router.delete("/agent/history/{conversation_id}")
def delete_history(conversation_id: str, db: Session = Depends(get_db)):
    from app.services.history_manager import HistoryManager
    manager = HistoryManager(db)
    conversation = manager.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    manager.delete_conversation(conversation_id)
    return {"message": "Conversation deleted"}

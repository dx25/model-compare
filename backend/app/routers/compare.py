from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.services.compare_engine import CompareEngine
from app.services.eval_set_manager import EvalSetManager
from app.models.compare_session import CompareSession

router = APIRouter()


class CompareRequest(BaseModel):
    case_id: str
    providers: list[tuple[str, str]]


class BatchCompareRequest(BaseModel):
    case_ids: list[str]
    providers: list[tuple[str, str]]


class StreamCompareRequest(BaseModel):
    providers: list[tuple[str, str]]
    prompt: str | None = None
    case_id: str | None = None
    session_id: str | None = None  # 追问时传入已有会话 ID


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


@router.post("/compare/stream")
async def stream_compare(request: StreamCompareRequest, db: Session = Depends(get_db)):
    # 解析 prompt
    if request.prompt:
        prompt = request.prompt
        case_id = None
    elif request.case_id:
        eval_manager = EvalSetManager(db)
        case = eval_manager.get_case(request.case_id)
        if not case:
            raise HTTPException(status_code=404, detail="Case not found")
        prompt = case.prompt
        case_id = case.id
    elif not request.session_id:
        raise HTTPException(
            status_code=400,
            detail="Either 'prompt', 'case_id', or 'session_id' must be provided"
        )
    else:
        prompt = None
        case_id = None

    if not request.providers:
        raise HTTPException(status_code=400, detail="At least one provider required")

    engine = CompareEngine(db)

    return StreamingResponse(
        engine.run_compare_stream(
            prompt=prompt,
            providers=request.providers,
            case_id=case_id,
            session_id=request.session_id,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        }
    )


# --- Compare Session History ---

@router.get("/compare/sessions")
def list_sessions(limit: int = 50, db: Session = Depends(get_db)):
    sessions = db.query(CompareSession).order_by(
        CompareSession.created_at.desc()
    ).limit(limit).all()
    return sessions


@router.get("/compare/sessions/{session_id}")
def get_session(session_id: str, db: Session = Depends(get_db)):
    session = db.query(CompareSession).filter(CompareSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.delete("/compare/sessions/{session_id}")
def delete_session(session_id: str, db: Session = Depends(get_db)):
    session = db.query(CompareSession).filter(CompareSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    db.delete(session)
    db.commit()
    return {"message": "Session deleted"}

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.services.compare_engine import CompareEngine
from app.services.eval_set_manager import EvalSetManager

router = APIRouter()


class CompareRequest(BaseModel):
    case_id: str
    providers: list[tuple[str, str]]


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

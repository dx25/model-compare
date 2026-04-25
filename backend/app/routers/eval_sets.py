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
def create_eval_set(config: EvalSetCreate, db: Session = Depends(get_db)):
    manager = EvalSetManager(db)
    return manager.create_eval_set(
        name=config.name,
        category=config.category,
        description=config.description
    )


@router.get("/eval-sets")
def list_eval_sets(category: str | None = None, db: Session = Depends(get_db)):
    manager = EvalSetManager(db)
    return manager.list_eval_sets(category=category)


@router.get("/eval-sets/{eval_set_id}")
def get_eval_set(eval_set_id: str, db: Session = Depends(get_db)):
    manager = EvalSetManager(db)
    eval_set = manager.get_eval_set(eval_set_id)
    if not eval_set:
        raise HTTPException(status_code=404, detail="Eval set not found")
    return eval_set


@router.delete("/eval-sets/{eval_set_id}")
def delete_eval_set(eval_set_id: str, db: Session = Depends(get_db)):
    manager = EvalSetManager(db)
    eval_set = manager.get_eval_set(eval_set_id)
    if not eval_set:
        raise HTTPException(status_code=404, detail="Eval set not found")
    manager.delete_eval_set(eval_set_id)
    return {"message": "Eval set deleted"}


@router.post("/eval-sets/{eval_set_id}/cases")
def add_case(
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
def get_cases(eval_set_id: str, db: Session = Depends(get_db)):
    manager = EvalSetManager(db)
    eval_set = manager.get_eval_set(eval_set_id)
    if not eval_set:
        raise HTTPException(status_code=404, detail="Eval set not found")
    return manager.get_cases(eval_set_id)


@router.delete("/eval-cases/{case_id}")
def delete_case(case_id: str, db: Session = Depends(get_db)):
    manager = EvalSetManager(db)
    case = manager.get_case(case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    manager.delete_case(case_id)
    return {"message": "Case deleted"}

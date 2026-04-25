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

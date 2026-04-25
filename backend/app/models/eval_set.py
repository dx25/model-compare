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

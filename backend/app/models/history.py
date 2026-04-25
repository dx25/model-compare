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

from sqlalchemy import Column, String, JSON, DateTime
from sqlalchemy.sql import func
from app.database import Base


class CompareSession(Base):
    __tablename__ = "compare_sessions"

    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=True)  # 会话标题，取自第一轮 prompt 前 50 字符
    prompt = Column(String, nullable=False)
    providers = Column(JSON, nullable=False)  # [[provider_id, model], ...]
    results = Column(JSON, default=list)       # 兼容旧数据
    messages = Column(JSON, default=list)      # 多轮消息数组
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

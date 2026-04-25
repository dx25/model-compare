from sqlalchemy import Column, String, JSON
from app.database import Base


class Provider(Base):
    __tablename__ = "providers"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    sdk_type = Column(String, nullable=False)  # "openai" or "anthropic"
    base_url = Column(String, nullable=False)
    api_key = Column(String, nullable=False)
    models = Column(JSON, default=list)

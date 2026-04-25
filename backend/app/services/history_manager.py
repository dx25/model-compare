import uuid
from sqlalchemy.orm import Session
from app.models.history import Conversation


class HistoryManager:
    def __init__(self, db: Session):
        self.db = db

    def save_conversation(self, title: str, messages: list[dict]) -> Conversation:
        conversation = Conversation(
            id=str(uuid.uuid4()),
            title=title,
            messages=messages
        )
        self.db.add(conversation)
        self.db.commit()
        self.db.refresh(conversation)
        return conversation

    def get_conversation(self, conversation_id: str) -> Conversation | None:
        return self.db.query(Conversation).filter(
            Conversation.id == conversation_id
        ).first()

    def list_conversations(self, limit: int = 50) -> list[Conversation]:
        return self.db.query(Conversation).order_by(
            Conversation.id.desc()
        ).limit(limit).all()

    def delete_conversation(self, conversation_id: str) -> None:
        conversation = self.get_conversation(conversation_id)
        if conversation:
            self.db.delete(conversation)
            self.db.commit()

from sqlalchemy.orm import Session
from fastapi import Depends

from app.db.session import get_db
from app.repositories.knowledge_repository import KnowledgeRepository


def get_knowledge_repository(db: Session = Depends(get_db)) -> KnowledgeRepository:
    return KnowledgeRepository(db)

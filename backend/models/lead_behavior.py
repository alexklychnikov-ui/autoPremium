from sqlalchemy import Column, Integer, String, ForeignKey, Text
from sqlalchemy.orm import relationship

from core.database import Base


class LeadBehavior(Base):
    """
    CREATE TABLE lead_behaviors (
        id SERIAL PRIMARY KEY,
        lead_id INTEGER NOT NULL UNIQUE REFERENCES leads(id) ON DELETE CASCADE,
        time_on_page_seconds INTEGER DEFAULT 0,
        buttons_clicked TEXT,
        cursor_hover_locations TEXT,
        return_frequency INTEGER DEFAULT 0
    );
    """

    __tablename__ = "lead_behaviors"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"), unique=True, nullable=False)
    time_on_page_seconds = Column(Integer, default=0)
    buttons_clicked = Column(Text)
    cursor_hover_locations = Column(Text)
    return_frequency = Column(Integer, default=0)

    lead = relationship("Lead", back_populates="behavior")


class LeadBehaviorCRUD:
    @staticmethod
    def create(db, lead_id: int, **kwargs):
        obj = LeadBehavior(lead_id=lead_id, **kwargs)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    @staticmethod
    def get_by_id(db, behavior_id: int):
        return db.query(LeadBehavior).filter(LeadBehavior.id == behavior_id).first()

    @staticmethod
    def get_by_lead_id(db, lead_id: int):
        return db.query(LeadBehavior).filter(LeadBehavior.lead_id == lead_id).first()

    @staticmethod
    def get_all(db, skip: int = 0, limit: int = 100):
        return db.query(LeadBehavior).offset(skip).limit(limit).all()

    @staticmethod
    def update(db, behavior_id: int, **kwargs):
        obj = db.query(LeadBehavior).filter(LeadBehavior.id == behavior_id).first()
        if not obj:
            return None
        for k, v in kwargs.items():
            if hasattr(obj, k) and k != "lead_id":
                setattr(obj, k, v)
        db.commit()
        db.refresh(obj)
        return obj

    @staticmethod
    def delete(db, behavior_id: int):
        obj = db.query(LeadBehavior).filter(LeadBehavior.id == behavior_id).first()
        if not obj:
            return False
        db.delete(obj)
        db.commit()
        return True

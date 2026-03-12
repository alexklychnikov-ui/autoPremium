from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from core.database import Base
from .lead_behavior import LeadBehavior


class Lead(Base):
    """
    CREATE TABLE leads (
        id SERIAL PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        surname VARCHAR(255) NOT NULL,
        patronymic VARCHAR(255),
        business_info TEXT,
        budget VARCHAR(100),
        contact_method VARCHAR(255),
        comments TEXT,
        business_niche VARCHAR(255),
        company_size VARCHAR(100),
        task_volume VARCHAR(255),
        role VARCHAR(100),
        business_size VARCHAR(100),
        need_volume VARCHAR(255),
        deadline VARCHAR(255),
        task_type VARCHAR(255),
        product_interest VARCHAR(255),
        preferred_contact_method VARCHAR(255),
        convenient_time VARCHAR(255),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """

    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    surname = Column(String(255), nullable=False)
    patronymic = Column(String(255))
    business_info = Column(String)
    budget = Column(String(100))
    contact_method = Column(String(255))
    comments = Column(String)
    business_niche = Column(String(255))
    company_size = Column(String(100))
    task_volume = Column(String(255))
    role = Column(String(100))
    business_size = Column(String(100))
    need_volume = Column(String(255))
    deadline = Column(String(255))
    task_type = Column(String(255))
    product_interest = Column(String(255))
    preferred_contact_method = Column(String(255))
    convenient_time = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    behavior = relationship("LeadBehavior", back_populates="lead", uselist=False)


class LeadCRUD:
    @staticmethod
    def create(db, **kwargs):
        obj = Lead(**kwargs)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    @staticmethod
    def get_by_id(db, lead_id: int):
        return db.query(Lead).filter(Lead.id == lead_id).first()

    @staticmethod
    def get_all(db, skip: int = 0, limit: int = 100):
        return db.query(Lead).offset(skip).limit(limit).all()

    @staticmethod
    def update(db, lead_id: int, **kwargs):
        obj = db.query(Lead).filter(Lead.id == lead_id).first()
        if not obj:
            return None
        for k, v in kwargs.items():
            if hasattr(obj, k):
                setattr(obj, k, v)
        db.commit()
        db.refresh(obj)
        return obj

    @staticmethod
    def delete(db, lead_id: int):
        obj = db.query(Lead).filter(Lead.id == lead_id).first()
        if not obj:
            return False
        db.query(LeadBehavior).filter(LeadBehavior.lead_id == lead_id).delete()
        db.delete(obj)
        db.commit()
        return True

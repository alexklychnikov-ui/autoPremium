from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func

from core.database import Base


class AdminConfig(Base):
    """
    CREATE TABLE admin_configs (
        id SERIAL PRIMARY KEY,
        key VARCHAR(100) NOT NULL UNIQUE,
        value TEXT NOT NULL,
        description VARCHAR(255),
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- Типичные ключи: 'services', 'budget_ranges'
    -- value хранит JSON: services = ["Услуга 1", "Услуга 2"], budget_ranges = [{"min": 0, "max": 100000, "label": "до 100к"}]
    """

    __tablename__ = "admin_configs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    key = Column(String(100), unique=True, nullable=False)
    value = Column(Text, nullable=False)
    description = Column(String(255))
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class AdminConfigCRUD:
    @staticmethod
    def create(db, key: str, value: str, description: str = None):
        obj = AdminConfig(key=key, value=value, description=description)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    @staticmethod
    def get_by_id(db, config_id: int):
        return db.query(AdminConfig).filter(AdminConfig.id == config_id).first()

    @staticmethod
    def get_by_key(db, key: str):
        return db.query(AdminConfig).filter(AdminConfig.key == key).first()

    @staticmethod
    def get_all(db, skip: int = 0, limit: int = 100):
        return db.query(AdminConfig).offset(skip).limit(limit).all()

    @staticmethod
    def update(db, config_id: int, **kwargs):
        obj = db.query(AdminConfig).filter(AdminConfig.id == config_id).first()
        if not obj:
            return None
        for k, v in kwargs.items():
            if hasattr(obj, k):
                setattr(obj, k, v)
        db.commit()
        db.refresh(obj)
        return obj

    @staticmethod
    def update_by_key(db, key: str, value: str, description: str = None):
        obj = db.query(AdminConfig).filter(AdminConfig.key == key).first()
        if not obj:
            return AdminConfigCRUD.create(db, key=key, value=value, description=description)
        obj.value = value
        if description is not None:
            obj.description = description
        db.commit()
        db.refresh(obj)
        return obj

    @staticmethod
    def delete(db, config_id: int):
        obj = db.query(AdminConfig).filter(AdminConfig.id == config_id).first()
        if not obj:
            return False
        db.delete(obj)
        db.commit()
        return True

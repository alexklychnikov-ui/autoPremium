from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func

from core.database import Base


class Admin(Base):
    """
    CREATE TABLE admins (
        id SERIAL PRIMARY KEY,
        username VARCHAR(100) NOT NULL UNIQUE,
        password_hash VARCHAR(255) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """

    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class AdminCRUD:
    @staticmethod
    def create(db, username: str, password_hash: str):
        obj = Admin(username=username, password_hash=password_hash)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    @staticmethod
    def get_by_id(db, admin_id: int):
        return db.query(Admin).filter(Admin.id == admin_id).first()

    @staticmethod
    def get_by_username(db, username: str):
        return db.query(Admin).filter(Admin.username == username).first()

    @staticmethod
    def count(db):
        return db.query(Admin).count()

    @staticmethod
    def get_all(db, skip: int = 0, limit: int = 100):
        return db.query(Admin).offset(skip).limit(limit).all()

from sqlalchemy import Column, Integer, Text, DateTime
from sqlalchemy.sql import func

from core.database import Base


class BehaviorMetric(Base):
    __tablename__ = "behavior_metrics"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    application_id = Column(Integer, default=0)
    time_on_page = Column(Integer, default=0)
    buttons_clicked = Column(Text)
    cursor_positions = Column(Text)
    return_frequency = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

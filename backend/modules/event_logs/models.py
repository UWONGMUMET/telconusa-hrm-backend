from datetime import datetime
from sqlalchemy import Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from db.base import Base

class EventLog(Base):
    __tablename__ = "event_logs"

    event_id: Mapped[str] = mapped_column(Text, primary_key=True)
    event_type: Mapped[str] = mapped_column(Text)
    direction: Mapped[str] = mapped_column(Text)
    partner_module: Mapped[str] = mapped_column(Text)
    entity_type: Mapped[str] = mapped_column(Text)
    entity_id: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, default="pending")
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

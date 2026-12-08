from datetime import date
from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column
from db.base import Base

class DisciplinaryAction(Base):
    __tablename__ = "disciplinary_actions"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[str] = mapped_column(ForeignKey("employees.id"))
    imposed_by_id: Mapped[str] = mapped_column(ForeignKey("employees.id"))
    action_type: Mapped[str] = mapped_column(Text)
    reason: Mapped[str] = mapped_column(Text)
    start_date: Mapped[date]
    end_date: Mapped[date | None]
    status: Mapped[str] = mapped_column(Text, default="active")

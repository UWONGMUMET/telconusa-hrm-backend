from datetime import datetime
from decimal import Decimal

from sqlalchemy import ForeignKey, DateTime, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column
from db.base import Base

class OvertimeRequest(Base):
    __tablename__ = "overtime_requests"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[str] = mapped_column(ForeignKey("employees.id"))
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    total_hours: Mapped[Decimal] = mapped_column(Numeric)
    reason: Mapped[str] = mapped_column(Text)
    is_emergency: Mapped[bool] = mapped_column(default=False)
    status: Mapped[str] = mapped_column(default="pending")  

class OvertimeApproval(Base):
    __tablename__ = "overtime_approvals"

    id: Mapped[int] = mapped_column(primary_key=True)
    overtime_request_id: Mapped[int] = mapped_column(ForeignKey("overtime_requests.id"))
    approver_id: Mapped[str] = mapped_column(ForeignKey("employees.id"))
    decision: Mapped[str] = mapped_column(Text)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    notes: Mapped[str | None] = mapped_column(Text)
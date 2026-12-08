from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Text, UniqueConstraint, ForeignKey, Numeric, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from db.base import Base

class LeaveType(Base):
    __tablename__ = "leave_types"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Text, unique=True)
    deducts_balance: Mapped[bool]

class LeaveBalance(Base):
    __tablename__ = "leave_balances"
    __table_args__ = (
        UniqueConstraint(
            "employee_id",
            "leave_type_id",
            "year",
            name="uq_leave_balance_employee_type_year"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[str] = mapped_column(ForeignKey("employees.id"))
    leave_type_id: Mapped[int] = mapped_column(ForeignKey("leave_types.id"))
    year: Mapped[int]
    entitled_days: Mapped[Decimal] = mapped_column(Numeric)
    used_days: Mapped[Decimal] = mapped_column(Numeric, default=Decimal("0"))

class LeaveRequest(Base):
    __tablename__ = "leave_requests"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[str] = mapped_column(ForeignKey("employees.id"))
    leave_type_id: Mapped[int] = mapped_column(ForeignKey("leave_types.id"))
    start_date: Mapped[date]
    end_date: Mapped[date]
    duration_days: Mapped[Decimal] = mapped_column(Numeric)
    day_part: Mapped[str | None] = mapped_column(Text)
    reason: Mapped[str | None] = mapped_column(Text)
    medical_proof_url: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, default="pending")

class LeaveApproval(Base):
    __tablename__ = "leave_approvals"

    id: Mapped[int] = mapped_column(primary_key=True)
    leave_request_id: Mapped[int] = mapped_column(ForeignKey("leave_requests.id"))
    approver_id: Mapped[str] = mapped_column(ForeignKey("employees.id"))
    step: Mapped[int]
    decision: Mapped[str] = mapped_column(Text, default="pending")
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True)) 
    notes: Mapped[str | None] = mapped_column(Text)

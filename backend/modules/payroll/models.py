from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import ForeignKey, Text, DateTime, UniqueConstraint, Numeric
from sqlalchemy.orm import Mapped, mapped_column
from db.base import Base

class PayrollPeriod(Base):
    __tablename__ = "payroll_periods"

    id: Mapped[int] = mapped_column(primary_key=True)
    start_date: Mapped[date]
    end_date: Mapped[date]
    planned_pay_date: Mapped[date]
    created_by_id: Mapped[str] = mapped_column(ForeignKey("employees.id"))
    status: Mapped[str] = mapped_column(Text, default="draft")
    locked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

class EmployeePayroll(Base):
    __tablename__ = "employee_payrolls"
    __table_args__ = (
        UniqueConstraint(
            "payroll_period_id",
            "employee_id",
            name="uq_employee_payroll_period_employee"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    payroll_period_id: Mapped[int] = mapped_column(ForeignKey("payroll_periods.id"))
    employee_id: Mapped[str] = mapped_column(ForeignKey("employees.id"))
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"))
    base_salary_snapshot: Mapped[Decimal] = mapped_column(Numeric)
    total_earnings: Mapped[Decimal] = mapped_column(Numeric, default=Decimal("0"))
    total_deductions: Mapped[Decimal] = mapped_column(Numeric, default=Decimal("0"))
    total_employer_cost: Mapped[Decimal] = mapped_column(Numeric, default=Decimal("0"))
    net_salary: Mapped[Decimal] = mapped_column(Numeric, default=Decimal("0"))
    calculation_status: Mapped[str] = mapped_column(Text, default="draft")
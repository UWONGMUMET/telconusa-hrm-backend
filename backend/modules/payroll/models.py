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

class SalaryComponent(Base):
    __tablename__ = "salary_components"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(Text, unique=True)
    name: Mapped[str] = mapped_column(Text)
    component_type: Mapped[str] = mapped_column(Text)
    source: Mapped[str] = mapped_column(Text)

class PayrollDetail(Base):
    __tablename__ = "payroll_details"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_payroll_id: Mapped[int] = mapped_column(ForeignKey("employee_payrolls.id"))
    salary_component_id: Mapped[int] = mapped_column(ForeignKey("salary_components.id"))
    amount: Mapped[Decimal] = mapped_column(Numeric)
    calculation_base: Mapped[Decimal | None] = mapped_column(Numeric)
    rate: Mapped[Decimal | None] = mapped_column(Numeric)
    external_source_reference: Mapped[str | None] = mapped_column(Text)

class PayrollApproval(Base):
    __tablename__ = "payroll_approvals"

    id: Mapped[int] = mapped_column(primary_key=True)
    payroll_period_id: Mapped[int] = mapped_column(ForeignKey("payroll_periods.id"))
    approver_id: Mapped[str] = mapped_column(ForeignKey("employees.id"))
    decision: Mapped[str] = mapped_column(Text)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    notes: Mapped[str | None] = mapped_column(Text)

class SalaryDisbursement(Base):
    __tablename__ = "salary_disbursements"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_payroll_id: Mapped[int] = mapped_column(ForeignKey("employee_payrolls.id"), unique=True)
    status: Mapped[str] = mapped_column(Text, default="pending")
    disbursed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    proof_reference: Mapped[str | None] = mapped_column(Text)
    verified_by_id: Mapped[str | None] = mapped_column(ForeignKey("employees.id"))
    notes: Mapped[str | None] = mapped_column(Text)

class Payslip(Base):
    __tablename__ = "payslips"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_payroll_id: Mapped[int] = mapped_column(ForeignKey("employee_payrolls.id"), unique=True)
    slip_number: Mapped[str] = mapped_column(Text, unique=True)
    issued_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    document_url: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, default="draft")

class PayrollCostSummary(Base):
    __tablename__ = "payroll_cost_summaries"
    __table_args__ = (
        UniqueConstraint(
            "payroll_period_id",
            "department_id",
            name="uq_payroll_cost_summary_period_department"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    payroll_period_id: Mapped[int] = mapped_column(ForeignKey("payroll_periods.id"))
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"))
    total_gross_salary: Mapped[Decimal] = mapped_column(Numeric)
    total_employer_cost: Mapped[Decimal] = mapped_column(Numeric)
    total_payroll_cost: Mapped[Decimal] = mapped_column(Numeric)
    send_status: Mapped[str] = mapped_column(Text, default="pending")
    finance_expense_reference: Mapped[str | None] = mapped_column(Text)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
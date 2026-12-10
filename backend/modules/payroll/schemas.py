from datetime import date, datetime
from typing import Self, Literal
from decimal import Decimal
from pydantic import BaseModel, model_validator, ConfigDict, Field

class PayrollPeriodCreate(BaseModel):
    start_date: date
    end_date: date
    planned_pay_date: date

    @model_validator(mode="after")
    def check_dates(self) -> Self:
        if self.end_date < self.start_date:
            raise ValueError("End date must be on or after start date")

        return self

class PayrollPeriodRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    start_date: date
    end_date: date
    planned_pay_date: date
    created_by_id: str
    status: str
    locked_at: datetime | None

class EmployeePayrollCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    employee_id: str = Field(min_length=1)

class EmployeePayrollRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    payroll_period_id: int
    employee_id: str
    department_id: int
    base_salary_snapshot: Decimal
    total_earnings: Decimal
    total_deductions: Decimal
    total_employer_cost: Decimal
    net_salary: Decimal
    calculation_status: str

class SalaryComponentCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    component_type: Literal["earning", "deduction", "employer_cost"]
    source: str = Field(min_length=1)

class SalaryComponentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    component_type: str
    source: str

class PayrollDetailCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    salary_component_id: int = Field(gt=0)
    amount: Decimal = Field(ge=0)
    calculation_base: Decimal | None = Field(default=None, ge=0)
    rate: Decimal | None = Field(default=None, ge=0)
    external_source_reference: str | None = None

class PayrollDetailRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_payroll_id: int
    salary_component_id: int
    amount: Decimal
    calculation_base: Decimal | None
    rate: Decimal | None
    external_source_reference: str | None

class PayrollApprovalCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    decision: Literal["approved", "rejected"]
    notes: str | None = None

class PayrollApprovalRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    payroll_period_id: int
    approver_id: str
    decision: str
    decided_at: datetime | None
    notes: str | None

class SalaryDisbursementCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    employee_payroll_id: int = Field(gt=0)
    notes: str | None = None

class SalaryDisbursementRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_payroll_id: int
    status: str
    disbursed_at: datetime | None
    proof_reference: str | None
    verified_by_id: str | None
    notes: str | None

class PayslipCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    employee_payroll_id: int = Field(gt=0)
    document_url: str | None = None

class PayslipRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_payroll_id: int
    slip_number: str
    issued_at: datetime | None
    document_url: str | None
    status: str

class PayrollCostSummaryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    payroll_period_id: int
    department_id: int
    total_gross_salary: Decimal
    total_employer_cost: Decimal
    total_payroll_cost: Decimal
    send_status: str
    finance_expense_reference: str | None
    sent_at: datetime | None
from datetime import date, datetime
from typing import Self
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
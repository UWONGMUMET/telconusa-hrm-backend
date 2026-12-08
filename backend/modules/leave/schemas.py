from datetime import date, datetime
from decimal import Decimal
from typing import Literal, Self
from pydantic import BaseModel, ConfigDict, Field, model_validator

class LeaveTypeCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    deducts_balance: bool

class LeaveTypeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    deducts_balance: bool

class LeaveBalanceCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    employee_id: str = Field(min_length=1)
    leave_type_id: int = Field(gt=0)
    year: int = Field(gt=0)
    entitled_days: Decimal = Field(ge=0)

class LeaveBalanceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: str
    leave_type_id: int
    year: int
    entitled_days: Decimal
    used_days: Decimal

class LeaveRequestCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    leave_type_id: int = Field(gt=0)
    start_date: date
    end_date: date
    day_part: Literal["morning", "afternoon"] | None = None
    reason: str | None = None
    medical_proof_url: str | None = None

    @model_validator(mode="after")
    def check_dates(self) -> Self:
        if self.end_date < self.start_date:
            raise ValueError("End date must be on or after start date")
        if self.start_date.year != self.end_date.year:
            raise ValueError("Leave dates must be in the same year")
        if self.day_part is not None and self.start_date != self.end_date:
            raise ValueError("Half-day leave must be on a single date")

        return self

class LeaveRequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: str
    leave_type_id: int
    start_date: date
    end_date: date
    duration_days: Decimal
    day_part: Literal["morning", "afternoon"] | None
    reason: str | None
    medical_proof_url: str | None
    status: str

class LeaveApprovalCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    decision: Literal["approved", "rejected"]
    notes: str | None = None

class LeaveApprovalRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    leave_request_id: int
    approver_id: str
    step: int
    decision: str
    decided_at: datetime | None
    notes: str | None

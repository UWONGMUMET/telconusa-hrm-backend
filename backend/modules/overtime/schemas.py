from datetime import UTC, datetime
from decimal import Decimal
from typing import Self, Literal
from pydantic import BaseModel, ConfigDict, AwareDatetime, Field, model_validator

class OvertimeRequestCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    start_time: AwareDatetime
    end_time: AwareDatetime
    reason: str = Field(min_length=1)
    is_emergency: bool = False

    @model_validator(mode="after")
    def check_time(self) -> Self:
        start_time = self.start_time.astimezone(UTC)
        end_time = self.end_time.astimezone(UTC)
        if end_time <= start_time:
            raise ValueError("End time must be after start time")
        return self

class OvertimeRequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: str
    start_time: datetime
    end_time: datetime
    total_hours: Decimal
    reason: str
    is_emergency: bool
    status: str

class OvertimeApprovalCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    decision: Literal["approved", "rejected"]
    notes: str | None = None

class OvertimeApprovalRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    overtime_request_id: int
    approver_id: str
    decision: str
    decided_at: datetime | None
    notes: str | None = None
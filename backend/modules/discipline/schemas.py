from datetime import date
from typing import Self
from pydantic import BaseModel, ConfigDict, Field, model_validator

class DisciplinaryActionCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    action_type: str = Field(min_length=1)
    reason: str = Field(min_length=1)
    start_date: date
    end_date: date | None = None

    @model_validator(mode="after")
    def check_dates(self) -> Self:
        if self.end_date is not None and self.end_date < self.start_date:
            raise ValueError("End date must be on or after start date")

        return self

class DisciplinaryActionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: str
    imposed_by_id: str
    action_type: str
    reason: str
    start_date: date
    end_date: date | None
    status: str
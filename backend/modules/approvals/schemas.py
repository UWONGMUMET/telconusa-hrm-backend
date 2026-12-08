from datetime import date
from typing import Self
from pydantic import BaseModel, ConfigDict, Field, model_validator

class ApprovalDelegationCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    delegator_id: str = Field(min_length=1)
    delegate_id: str = Field(min_length=1)
    start_date: date
    end_date: date | None = None

    @model_validator(mode="after")
    def check_delegation(self) -> Self:
        if self.delegator_id == self.delegate_id:
            raise ValueError("Delegator and delegate cannot be the same person")
        if self.end_date is not None and self.end_date < self.start_date:
            raise ValueError("End date must be after start date")

        return self

class ApprovalDelegationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    delegator_id: str
    delegate_id: str
    start_date: date
    end_date: date | None
    is_active: bool

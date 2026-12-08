from datetime import date
from typing import Self
from pydantic import BaseModel, ConfigDict, Field, model_validator

class CertificateCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1)
    certificate_number: str = Field(min_length=1)
    issue_date: date
    expiry_date: date
    document_url: str | None = None

    @model_validator(mode="after")
    def check_dates(self) -> Self:
        if self.expiry_date < self.issue_date:
            raise ValueError("Expiry date must be on or after issue date")

        return self

class CertificateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: str
    name: str
    certificate_number: str
    issue_date: date
    expiry_date: date
    document_url: str | None
    status: str
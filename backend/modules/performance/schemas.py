from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field

class PerformanceReviewCreate(BaseModel):
    year: int = Field(ge=1, le=9999)
    quarter: int = Field(ge=1, le=4)
    kpi_score: Decimal = Field(ge=0, le=100)
    behavior_score: Decimal = Field(ge=0, le=100)
    attendance_score: Decimal = Field(ge=0, le=100)
    final_score: Decimal = Field(ge=0, le=100)

class PerformanceReviewRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: str
    reviewer_id: str
    year: int
    quarter: int
    kpi_score: Decimal
    behavior_score: Decimal
    attendance_score: Decimal
    final_score: Decimal
    kpi_source: str
    external_kpi_reference: str | None
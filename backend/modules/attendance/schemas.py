from datetime import time, date
from typing import Self
from pydantic import BaseModel, ConfigDict, Field, model_validator

class ShiftCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_lenght=1)
    start_time: time
    end_time: time

    @model_validator(mode="after")
    def check_times(self) -> Self:
        if self.start_time.tzinfo is not None or self.end_time.tzinfo is not None:
            raise ValueError("Use local times without a time zone")
        if self.start_time == self.end_time:
            raise ValueError("Start and end times must be different")

        return self

class ShiftRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    start_time: time
    end_time: time
    crosses_midnight: bool

class ScheduleCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    employee_id: str
    shift_id: int
    schedule_date: date
    duty_location: str | None = None

class ScheduleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: str
    shift_id: int
    schedule_date: date
    duty_location: str | None 
    status: str
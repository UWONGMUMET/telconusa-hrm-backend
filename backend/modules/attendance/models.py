from datetime import time, date
from sqlalchemy import Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from db.base import Base

class Shift(Base):
    __tablename__ = "shifts"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    start_time: Mapped[time]
    end_time: Mapped[time]
    crosses_midnight: Mapped[bool]

class ShiftSchedule(Base):
    __tablename__ = "shift_schedules"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[str] = mapped_column(ForeignKey("employees.id"))
    shift_id: Mapped[int] = mapped_column(ForeignKey("shifts.id"))
    schedule_date: Mapped[date]
    duty_location: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text)
from sqlalchemy import select
from sqlalchemy.orm import Session

from modules.attendance.models import Shift, ShiftSchedule
from modules.attendance.schemas import ShiftCreate, ScheduleCreate
from modules.employees.models import Employee

def list_shifts(db: Session) -> list[Shift]:
    query = select(Shift).order_by(Shift.name, Shift.id)
    shifts = db.scalars(query)
    return list(shifts)

def create_shifts(db: Session, data: ShiftCreate) -> Shift | None:
    shift = Shift(
        name=data.name,
        start_time=data.start_time,
        end_time=data.end_time,
        crosses_midnight=data.end_time < data.start_time
    )

    db.add(shift)
    db.commit()
    db.refresh(shift)
    return shift

def list_schedules(db: Session, employee_id: str) -> list[ShiftSchedule] | None:
    employee = db.get(Employee, employee_id)
    if employee is None:
        return None

    query = select(ShiftSchedule).where(
        ShiftSchedule.employee_id == employee_id
    ).order_by(
        ShiftSchedule.schedule_date, 
        ShiftSchedule.id
    )

    schedule = db.scalars(query)
    return list(schedule)

def create_schedule(db: Session, data: ScheduleCreate) -> ShiftSchedule | None:
    employee = db.get(Employee, data.employee_id)
    if employee is None:
        return None

    shift = db.get(Shift, data.shift_id)
    if shift is None:
        return None

    schedule = ShiftSchedule(
        employee_id=data.employee_id,
        shift_id=data.shift_id,
        schedule_date=data.schedule_date,
        duty_location=data.duty_location,
        status="scheduled"
    )

    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return schedule
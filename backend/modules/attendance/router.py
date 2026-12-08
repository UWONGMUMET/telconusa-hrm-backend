from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.auth.authentication import get_current_user
from core.auth.authorization import require_hr_manager
from modules.access.models import User
from db.session import get_db
from modules.attendance import services
from modules.attendance.schemas import (
    ShiftCreate, 
    ShiftRead,
    ScheduleCreate,
    ScheduleRead
)

router = APIRouter(prefix="/shifts", tags=["attendance"])
shift_schedules_router = APIRouter(prefix="/shift-schedules", tags=["attendance"])
Database = Annotated[Session, Depends(get_db)]

@router.get(
    "",
    response_model=list[ShiftRead],
    dependencies=[Depends(get_current_user)]
)
def list_shifts(db: Database):
    return services.list_shifts(db)

@router.post(
    "",
    response_model=ShiftRead, 
    status_code=201,
    dependencies=[Depends(require_hr_manager)]
)
def create_shift(data: ShiftCreate, db: Database):
    return services.create_shifts(db, data)

@shift_schedules_router.get(
    "/me",
    response_model=list[ScheduleRead]
)
def list_schedules(db: Database, user: User = Depends(get_current_user)):
    return services.list_schedules(db, user.employee_id)

@shift_schedules_router.post(
    "",
    response_model=ScheduleRead,
    status_code=201,
    dependencies=[Depends(require_hr_manager)]
)
def create_schedule(data: ScheduleCreate, db: Database):
    schedule = services.create_schedule(db, data)
    if schedule is None:
        return None
    return schedule
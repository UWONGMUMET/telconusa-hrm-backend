from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.auth.authorization import require_hr_manager
from db.session import get_db
from modules.event_logs import services
from modules.event_logs.schemas import EventLogCreate, EventLogRead

router = APIRouter(
    prefix="/event-logs",
    tags=["event-logs"],
    dependencies=[Depends(require_hr_manager)]
)
Database = Annotated[Session, Depends(get_db)]

@router.get("", response_model=list[EventLogRead])
def list_event_logs(db: Database):
    return services.list_event_logs(db)

@router.post("", response_model=EventLogRead, status_code=201)
def create_event_log(data: EventLogCreate, db: Database):
    return services.create_event_log(db, data)
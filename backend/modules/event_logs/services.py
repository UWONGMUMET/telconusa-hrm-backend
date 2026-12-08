from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from modules.event_logs.models import EventLog
from modules.event_logs.schemas import EventLogCreate

def list_event_logs(db: Session) -> list[EventLog]:
    query = select(EventLog).order_by(EventLog.event_id)
    event_logs = db.scalars(query)
    return list(event_logs)

def create_event_log(db: Session, data: EventLogCreate) -> EventLog:
    event_log = EventLog(
        event_id=data.event_id,
        event_type=data.event_type,
        direction=data.direction,
        partner_module=data.partner_module,
        entity_type=data.entity_type,
        entity_id=data.entity_id
    )
    db.add(event_log)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()

        if db.get(EventLog, data.event_id) is not None:
            raise HTTPException(status_code=409, detail="Event ID already exists") from None
        raise 

    db.refresh(event_log)
    return event_log 
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from modules.discipline.models import DisciplinaryAction
from modules.discipline.schemas import DisciplinaryActionCreate
from modules.employees.models import Employee

def list_disciplinary_actions(db: Session, employee_id: str) -> list[DisciplinaryAction]:
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")

    query = select(DisciplinaryAction).where(
        DisciplinaryAction.employee_id == employee_id
    ).order_by(
        DisciplinaryAction.start_date.desc(),
        DisciplinaryAction.id.desc()
    )
    actions = db.scalars(query)
    return list(actions)

def create_disciplinary_action(
    db: Session,
    employee_id: str,
    imposed_by_id: str,
    data: DisciplinaryActionCreate
) -> DisciplinaryAction:
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")

    action = DisciplinaryAction(
        employee_id=employee_id,
        imposed_by_id=imposed_by_id,
        action_type=data.action_type,
        reason=data.reason,
        start_date=data.start_date,
        end_date=data.end_date
    )
    db.add(action)
    db.commit()
    db.refresh(action)
    return action
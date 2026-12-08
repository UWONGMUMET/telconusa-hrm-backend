from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.auth.authorization import require_hr_manager
from db.session import get_db
from modules.access.models import User
from modules.discipline import services
from modules.discipline.schemas import DisciplinaryActionCreate, DisciplinaryActionRead

router = APIRouter(
    prefix="/employees/{employee_id}/disciplinary-actions",
    tags=["discipline"]
)

Database = Annotated[Session, Depends(get_db)]
HRManager = Annotated[User, Depends(require_hr_manager)]

@router.get(
    "",
    response_model=list[DisciplinaryActionRead],
    dependencies=[Depends(require_hr_manager)]
)
def list_disciplinary_actions(employee_id: str, db: Database):
    return services.list_disciplinary_actions(db, employee_id)

@router.post("", response_model=DisciplinaryActionRead, status_code=201)
def create_disciplinary_action(
    employee_id: str,
    data: DisciplinaryActionCreate,
    db: Database,
    current_user: HRManager
):
    return services.create_disciplinary_action(
        db, employee_id, current_user.employee_id, data
    )
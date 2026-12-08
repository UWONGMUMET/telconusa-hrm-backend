from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db.session import get_db
from core.auth.authentication import get_current_user
from core.auth.authorization import require_hr_manager
from modules.access.models import User
from modules.overtime import services
from modules.overtime.schemas import (
    OvertimeRequestCreate, 
    OvertimeRequestRead,
    OvertimeApprovalCreate,
    OvertimeApprovalRead
)

router = APIRouter(prefix="/overtime", tags=["overtime"])
Database = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]
HRManager = Annotated[User, Depends(require_hr_manager)]

@router.post(
    "/requests",
    response_model=OvertimeRequestRead,
    status_code=201
)
def create_overtime_request(
    data: OvertimeRequestCreate, db: Database, current_user: CurrentUser
):
    return services.create_overtime_request(db, current_user.employee_id, data)

@router.get(
    "/requests/me",
    response_model=list[OvertimeRequestRead]
)
def list_my_overtime_requests(db: Database, current_user: CurrentUser):
    return services.list_overtime_requests(db, current_user.employee_id)

@router.get(
    "/requests/pending",
    response_model=list[OvertimeRequestRead]
)
def list_pending_overtime_requests(db: Database, current_user: HRManager):
    return services.list_pending_overtime_requests(db, current_user.employee_id)

@router.post(
    "/requests/{overtime_request_id}/decide",
    response_model=OvertimeApprovalRead,
    status_code=201
)
def decide_overtime_request(
    db: Database,
    current_user: HRManager,
    overtime_request_id: int,
    data: OvertimeApprovalCreate
):
    return services.decide_overtime_request(db, current_user.employee_id, overtime_request_id, data)
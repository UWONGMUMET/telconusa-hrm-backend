from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db.session import get_db
from core.auth.authentication import get_current_user
from core.auth.authorization import require_hr_manager
from modules.access.models import User
from modules.leave.schemas import (
    LeaveApprovalCreate,
    LeaveApprovalRead,
    LeaveTypeCreate,
    LeaveTypeRead,
    LeaveBalanceCreate,
    LeaveBalanceRead,
    LeaveRequestCreate,
    LeaveRequestRead
)
from modules.leave import services

router = APIRouter(prefix="/leave", tags=["leave"])

Database = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]

@router.get(
    "/types",
    response_model=list[LeaveTypeRead],
    dependencies=[Depends(get_current_user)],
)
def list_leave_types(db: Database):
    return services.list_leave_types(db)

@router.post(
    "/types",
    response_model=LeaveTypeRead,
    status_code=201,
    dependencies=[Depends(require_hr_manager)],
)
def create_leave_type(data: LeaveTypeCreate, db: Database):
    return services.create_leave_type(db, data)

@router.get(
    "/balances/me",
    response_model=list[LeaveBalanceRead]
)
def list_my_leave_balances(db: Database, current_user: CurrentUser):
    return services.list_leave_balances(db, current_user.employee_id)

@router.post(
    "/balances",
    response_model=LeaveBalanceRead,
    status_code=201,
    dependencies=[Depends(require_hr_manager)],
)
def create_leave_balance(data: LeaveBalanceCreate, db: Database):
    return services.create_leave_balance(db, data)

@router.get(
    "/requests/me",
    response_model=list[LeaveRequestRead]
)
def list_my_leave_requests(db: Database, current_user: CurrentUser):
    return services.list_leave_requests(db, current_user.employee_id)

@router.post(
    "/requests",
    response_model=LeaveRequestRead,
    status_code=201
)
def create_leave_request(data: LeaveRequestCreate, db: Database, current_user: CurrentUser):
    return services.create_leave_request(db, current_user.employee_id, data)

@router.get("/requests/pending", response_model=list[LeaveRequestRead])
def list_pending_leave_requests(db: Database, user: CurrentUser):
    return services.list_pending_requests(db, user)


@router.post(
    "/requests/{request_id}/decision",
    response_model= LeaveApprovalRead,
    status_code=201,
)
def decide_leave_request(
    request_id: int,
    data:   LeaveApprovalCreate,
    db: Database,
    user: CurrentUser,
):
    return services.decide_leave_request(db, request_id, user, data)

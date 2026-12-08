from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.auth.authorization import require_hr_manager
from db.session import get_db
from modules.approvals import services
from modules.approvals.schemas import (
    ApprovalDelegationCreate,
    ApprovalDelegationRead
)

router = APIRouter(
    prefix="/approval-delegations",
    tags=["approvals"],
    dependencies=[Depends(require_hr_manager)]
)
Database = Annotated[Session, Depends(get_db)]

@router.get("", response_model=list[ApprovalDelegationRead])
def list_approval_delegations(db: Database):
    return services.list_approval_delegations(db)

@router.post("", response_model=ApprovalDelegationRead, status_code=201)
def create_approval_delegation(data: ApprovalDelegationCreate, db: Database):
    return services.create_approval_delegation(db, data)
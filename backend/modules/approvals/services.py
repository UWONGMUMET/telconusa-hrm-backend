from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from modules.approvals.models import ApprovalDelegation
from modules.approvals.schemas import ApprovalDelegationCreate
from modules.employees.models import Employee

def list_approval_delegations(db: Session) -> list[ApprovalDelegation]:
    query = select(ApprovalDelegation).order_by(
        ApprovalDelegation.start_date,
        ApprovalDelegation.id
    )
    approval_delegations = db.scalars(query)
    return approval_delegations.all()

def create_approval_delegation(db: Session, data: ApprovalDelegationCreate) -> ApprovalDelegation:
    delegator = db.get(Employee, data.delegator_id)
    if not delegator:
        raise HTTPException(status_code=404, detail="Delegator not found")
    
    delegate = db.get(Employee, data.delegate_id)
    if not delegate:
        raise HTTPException(status_code=404, detail="Delegate not found")

    approval_delegation = ApprovalDelegation(
        delegator_id=data.delegator_id,
        delegate_id=data.delegate_id,
        start_date=data.start_date,
        end_date=data.end_date,
        is_active=True
    )
    db.add(approval_delegation)
    db.commit()
    db.refresh(approval_delegation)
    return approval_delegation
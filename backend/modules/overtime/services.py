from datetime import UTC, datetime
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.orm import Session

from modules.overtime.models import OvertimeRequest, OvertimeApproval
from modules.overtime.schemas import OvertimeRequestCreate, OvertimeApprovalCreate

def list_overtime_requests(db: Session, employee_id: str) -> list[OvertimeRequest]:
    query = select(OvertimeRequest).where(
        OvertimeRequest.employee_id == employee_id
    ).order_by(
        OvertimeRequest.start_time,
        OvertimeRequest.id
    ) 
    overtime_requests = db.scalars(query)
    return overtime_requests.all()

def create_overtime_request(db: Session, employee_id: str, data: OvertimeRequestCreate) -> OvertimeRequest:
    overtime_request = OvertimeRequest(
        employee_id=employee_id,
        start_time=data.start_time.astimezone(UTC),
        end_time=data.end_time.astimezone(UTC),
        total_hours=Decimal((data.end_time - data.start_time).total_seconds() / 3600),
        reason=data.reason,
        is_emergency=data.is_emergency,
        status="pending"
    )
    db.add(overtime_request)
    db.commit()
    db.refresh(overtime_request)
    return overtime_request

def list_pending_overtime_requests(db: Session, approver_id: str) -> list[OvertimeRequest]:
    query = select(OvertimeRequest).where(
        OvertimeRequest.status == "pending",
        OvertimeRequest.employee_id != approver_id
    ).order_by(
        OvertimeRequest.start_time,
        OvertimeRequest.id
    )
    overtime_requests = db.scalars(query)
    return overtime_requests.all()

def decide_overtime_request(db: Session, approver_id: str, overtime_request_id: int, data: OvertimeApprovalCreate) -> OvertimeApproval:
    overtime_request = db.get(OvertimeRequest, overtime_request_id)
    if not overtime_request:
        raise ValueError("Overtime request not found")
    if overtime_request.employee_id == approver_id:
        raise ValueError("You cannot approve your own overtime request")
    if overtime_request.status != "pending":
        raise ValueError("Overtime request has already been decided")

    overtime_approval = OvertimeApproval(
        overtime_request_id=overtime_request_id,
        approver_id=approver_id,
        decision=data.decision,
        decided_at=datetime.now(UTC),
        notes=data.notes
    )
    overtime_request.status = data.decision
    db.add(overtime_approval)
    db.commit()
    db.refresh(overtime_approval)
    return overtime_approval
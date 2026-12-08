from datetime import datetime, timezone
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from modules.leave.models import LeaveType, LeaveBalance, LeaveRequest, LeaveApproval
from modules.leave.schemas import (
    LeaveTypeCreate,
    LeaveBalanceCreate,
    LeaveRequestCreate,
    LeaveApprovalCreate
)
from modules.employees.models import Employee
from modules.access.models import User
from modules.access.services import list_roles

def list_leave_types(db: Session) -> list[LeaveType]:
    query = select(LeaveType).order_by(LeaveType.name)
    leave_types = db.scalars(query)
    return list(leave_types)

def create_leave_type(db: Session, data: LeaveTypeCreate) -> LeaveType:
    leave_type = LeaveType(
        name=data.name,
        deducts_balance=data.deducts_balance
    )
    db.add(leave_type)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409, detail="Leave type already exists"
        ) from None

    db.refresh(leave_type)
    return leave_type

def list_leave_balances(db: Session, employee_id: str) -> list[LeaveBalance]:
    query = select(LeaveBalance).where(
        LeaveBalance.employee_id == employee_id
    ).order_by(
        LeaveBalance.year.desc(),
        LeaveBalance.leave_type_id
    )
    leave_balances = db.scalars(query)
    return list(leave_balances)

def create_leave_balance(db: Session, data: LeaveBalanceCreate) -> LeaveBalance:
    employee = db.get(Employee, data.employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")

    leave_type = db.get(LeaveType, data.leave_type_id)
    if leave_type is None:
        raise HTTPException(status_code=404, detail="Leave type not found")

    if not leave_type.deducts_balance:
        raise HTTPException(
            status_code=400, detail="Leave type does not deduct from balance"
        )

    balance = LeaveBalance(
        employee_id=data.employee_id,
        leave_type_id=data.leave_type_id,
        year=data.year,
        entitled_days=data.entitled_days,
        used_days=Decimal("0")
    )
    db.add(balance)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409, detail="Leave balance for this year already exists"
        ) from None

    db.refresh(balance)
    return balance

def list_leave_requests(db: Session, employee_id: str) -> list[LeaveRequest]:
    query = select(LeaveRequest).where(
        LeaveRequest.employee_id == employee_id
    ).order_by(
        LeaveRequest.start_date.desc(),
        LeaveRequest.id
    )
    leave_requests = db.scalars(query)
    return list(leave_requests)

def create_leave_request(db: Session, employee_id: str, data: LeaveRequestCreate) -> LeaveRequest:
    leave_type = db.get(LeaveType, data.leave_type_id)
    if leave_type is None:
        raise HTTPException(status_code=404, detail="Leave type not found")

    days = (data.end_date - data.start_date).days + 1
    duration_days = Decimal(days)
    if data.day_part is not None:
        duration_days = Decimal("0.5")

    leave_request = LeaveRequest(
        employee_id=employee_id,
        leave_type_id=data.leave_type_id,
        start_date=data.start_date,
        end_date=data.end_date,
        duration_days=duration_days,
        day_part=data.day_part,
        reason=data.reason,
        medical_proof_url=data.medical_proof_url,
        status="pending"
    )
    db.add(leave_request)
    db.commit()
    db.refresh(leave_request)
    return leave_request

def list_pending_requests(db: Session, user: User) -> list[LeaveRequest]:
    query = select(LeaveRequest).where(
        LeaveRequest.status == "pending",
        LeaveRequest.employee_id != user.employee_id
    ).order_by(
        LeaveRequest.start_date,
        LeaveRequest.id
    )

    if "hr_manager" not in list_roles(db, user.id):
        query = query.join(Employee, Employee.id == LeaveRequest.employee_id).where(
            Employee.manager_id == user.employee_id
        )
    leave_requests = db.scalars(query)
    return list(leave_requests)

def decide_leave_request(
    db: Session, request_id: int, user: User, data: LeaveApprovalCreate
) -> LeaveApproval:
    leave_request = db.get(LeaveRequest, request_id, with_for_update=True)
    if leave_request is None:
        raise HTTPException(status_code=404, detail="Leave request not found")

    employee = db.get(Employee, leave_request.employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")

    is_own_request = employee.id == user.employee_id
    is_manager = employee.manager_id == user.employee_id
    roles = list_roles(db, user.id)
    if is_own_request or (not is_manager and "hr_manager" not in roles):
        raise HTTPException(status_code=403, detail="You cannot review this request")

    if leave_request.status != "pending":
        raise HTTPException(status_code=409, detail="Leave request already reviewed")

    leave_type = db.get(LeaveType, leave_request.leave_type_id)
    if leave_type is None:
        raise HTTPException(status_code=404, detail="Leave type not found")

    if data.decision == "approved" and leave_type.deducts_balance:
        query = select(LeaveBalance).where(
            LeaveBalance.employee_id == leave_request.employee_id,
            LeaveBalance.leave_type_id == leave_request.leave_type_id,
            LeaveBalance.year == leave_request.start_date.year
        ).with_for_update()
        balance = db.scalar(query)
        if balance is None:
            raise HTTPException(status_code=409, detail="Leave balance is missing")

        available_days = balance.entitled_days - balance.used_days
        if available_days < leave_request.duration_days:
            raise HTTPException(status_code=409, detail="Not enough leave days")

        balance.used_days += leave_request.duration_days

    approval = LeaveApproval(
        leave_request_id=leave_request.id,
        approver_id=user.employee_id,
        step=1,
        decision=data.decision,
        decided_at=datetime.now(timezone.utc),
        notes=data.notes
    )
    leave_request.status = data.decision

    db.add(approval)
    db.commit()
    db.refresh(approval)
    return approval
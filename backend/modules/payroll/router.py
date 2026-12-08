from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db.session import get_db
from core.auth.authorization import require_hr_manager
from modules.access.models import User
from modules.payroll import services
from modules.payroll.schemas import (
    PayrollPeriodRead, 
    PayrollPeriodCreate,
    EmployeePayrollRead,
    EmployeePayrollCreate
)

router = APIRouter(prefix="/payroll-periods", tags=["payroll"])
Database = Annotated[Session, Depends(get_db)]
HRManager = Annotated[User, Depends(require_hr_manager)]

@router.get(
    "",
    response_model=list[PayrollPeriodRead],
    dependencies=[Depends(require_hr_manager)]
)
def list_payroll_periods(db: Database):
    return services.list_payroll_periods(db)

@router.post("", response_model=PayrollPeriodRead, status_code=201)
def create_payroll_period(
    data: PayrollPeriodCreate, db: Database, current_user: HRManager
):
    return services.create_payroll_period(db, current_user.employee_id, data)

@router.get(
    "/{payroll_period_id}/employee-payrolls",
    response_model=list[EmployeePayrollRead],
    dependencies=[Depends(require_hr_manager)]
)
def list_employee_payrolls(payroll_period_id: int, db: Database):
    return services.list_employee_payrolls(db, payroll_period_id)

@router.post(
    "/{payroll_period_id}/employee-payrolls",
    response_model=EmployeePayrollRead,
    status_code=201,
    dependencies=[Depends(require_hr_manager)]
)
def create_employee_payroll(
    payroll_period_id: int, data: EmployeePayrollCreate, db: Database
):
    return services.create_employee_payroll(db, payroll_period_id, data)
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
    EmployeePayrollCreate,
    SalaryComponentRead,
    SalaryComponentCreate,
    PayrollDetailRead,
    PayrollDetailCreate,
    PayrollApprovalRead,
    PayrollApprovalCreate,
    SalaryDisbursementRead,
    SalaryDisbursementCreate,
    PayslipRead,
    PayslipCreate,
    PayrollCostSummaryRead
)

router = APIRouter(prefix="/payroll-periods", tags=["payroll"])
salary_components_router = APIRouter(
    prefix="/salary-components",
    tags=["payroll"],
    dependencies=[Depends(require_hr_manager)]
)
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

@salary_components_router.get("", response_model=list[SalaryComponentRead])
def list_salary_components(db: Database):
    return services.list_salary_components(db)

@salary_components_router.post(
    "", 
    response_model=SalaryComponentRead, 
    status_code=201
)
def create_salary_component(data: SalaryComponentCreate, db: Database):
    return services.create_salary_component(db, data)

@router.get(
    "/{payroll_period_id}/employee-payrolls/{employee_payroll_id}/details",
    response_model=list[PayrollDetailRead],
    dependencies=[Depends(require_hr_manager)]
)
def list_payroll_details(
    payroll_period_id: int, employee_payroll_id: int, db: Database
):
    return services.list_payroll_details(db, payroll_period_id, employee_payroll_id)

@router.post(
    "/{payroll_period_id}/employee-payrolls/{employee_payroll_id}/details",
    response_model=PayrollDetailRead,
    status_code=201,
    dependencies=[Depends(require_hr_manager)]
)
def create_payroll_detail(
    payroll_period_id: int,
    employee_payroll_id: int,
    data: PayrollDetailCreate,
    db: Database
):
    return services.create_payroll_detail(
        db, payroll_period_id, employee_payroll_id, data
    )

@router.post("/{payroll_period_id}/calculate", response_model=PayrollPeriodRead)
def calculate_payroll_period(
    payroll_period_id: int, db: Database, current_user: HRManager
):
    return services.calculate_payroll_period(
        db, payroll_period_id, current_user.employee_id
    )

@router.get(
    "/{payroll_period_id}/approvals",
    response_model=list[PayrollApprovalRead],
    dependencies=[Depends(require_hr_manager)]
)
def list_payroll_approvals(payroll_period_id: int, db: Database):
    return services.list_payroll_approvals(db, payroll_period_id)

@router.post(
    "/{payroll_period_id}/approvals",
    response_model=PayrollApprovalRead,
    status_code=201
)
def decide_payroll_period(
    payroll_period_id: int,
    data: PayrollApprovalCreate,
    db: Database,
    current_user: HRManager
):
    return services.decide_payroll_period(
        db, payroll_period_id, current_user.employee_id, data
    )

@router.get(
    "/{payroll_period_id}/disbursements",
    response_model=list[SalaryDisbursementRead],
    dependencies=[Depends(require_hr_manager)]
)
def list_salary_disbursements(payroll_period_id: int, db: Database):
    return services.list_salary_disbursements(db, payroll_period_id)

@router.post(
    "/{payroll_period_id}/disbursements",
    response_model=SalaryDisbursementRead,
    status_code=201,
    dependencies=[Depends(require_hr_manager)]
)
def create_salary_disbursement(
    payroll_period_id: int, data: SalaryDisbursementCreate, db: Database
):
    return services.create_salary_disbursement(db, payroll_period_id, data)

@router.get(
    "/{payroll_period_id}/payslips",
    response_model=list[PayslipRead],
    dependencies=[Depends(require_hr_manager)]
)
def list_payslips(payroll_period_id: int, db: Database):
    return services.list_payslips(db, payroll_period_id)

@router.post(
    "/{payroll_period_id}/payslips",
    response_model=PayslipRead,
    status_code=201,
    dependencies=[Depends(require_hr_manager)]
)
def create_payslip(payroll_period_id: int, data: PayslipCreate, db: Database):
    return services.create_payslip(db, payroll_period_id, data)

@router.post(
    "/{payroll_period_id}/payslips/{payslip_id}/publish",
    response_model=PayslipRead,
    dependencies=[Depends(require_hr_manager)]
)
def publish_payslip(payroll_period_id: int, payslip_id: int, db: Database):
    return services.publish_payslip(db, payroll_period_id, payslip_id)

@router.post(
    "/{payroll_period_id}/cost-summaries/generate",
    response_model=list[PayrollCostSummaryRead],
    dependencies=[Depends(require_hr_manager)]
)
def generate_payroll_cost_summaries(payroll_period_id: int, db: Database):
    return services.generate_payroll_cost_summaries(db, payroll_period_id)

@router.get(
    "/{payroll_period_id}/cost-summaries",
    response_model=list[PayrollCostSummaryRead],
    dependencies=[Depends(require_hr_manager)]
)
def list_payroll_cost_summaries(payroll_period_id: int, db: Database):
    return services.list_payroll_cost_summaries(db, payroll_period_id)
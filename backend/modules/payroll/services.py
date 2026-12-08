from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from modules.payroll.models import PayrollPeriod, EmployeePayroll
from modules.payroll.schemas import PayrollPeriodCreate, EmployeePayrollCreate
from modules.departments.models import Job
from modules.employees.models import Employee

def list_payroll_periods(db: Session) -> list[PayrollPeriod]:
    query = select(PayrollPeriod).order_by(
        PayrollPeriod.start_date,
        PayrollPeriod.id
    )
    payroll_periods = db.scalars(query)
    return list(payroll_periods)

def create_payroll_period(db: Session, created_by_id: str, data: PayrollPeriodCreate) -> PayrollPeriod:
    payroll_period = PayrollPeriod(
        start_date=data.start_date,
        end_date=data.end_date,
        planned_pay_date=data.planned_pay_date,
        created_by_id=created_by_id
    )

    db.add(payroll_period)
    db.commit()
    db.refresh(payroll_period)
    return payroll_period

def list_employee_payrolls(
    db: Session, payroll_period_id: int
) -> list[EmployeePayroll]:
    payroll_period = db.get(PayrollPeriod, payroll_period_id)
    if payroll_period is None:
        raise HTTPException(status_code=404, detail="Payroll period not found")

    query = select(EmployeePayroll).where(
        EmployeePayroll.payroll_period_id == payroll_period_id
    ).order_by(EmployeePayroll.id)

    employee_payrolls = db.scalars(query)
    return list(employee_payrolls)

def create_employee_payroll(
    db: Session, payroll_period_id: int, data: EmployeePayrollCreate
) -> EmployeePayroll:
    payroll_period = db.get(PayrollPeriod, payroll_period_id, with_for_update=True)
    if payroll_period is None:
        raise HTTPException(status_code=404, detail="Payroll period not found")

    if payroll_period.status != "draft" or payroll_period.locked_at is not None:
        raise HTTPException(status_code=409, detail="Payroll period is not editable")

    employee = db.get(Employee, data.employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")

    job = db.get(Job, employee.job_id)
    if job is None:
        raise HTTPException(status_code=409, detail="Employee job not found")

    employee_payroll = EmployeePayroll(
        payroll_period_id=payroll_period_id,
        employee_id=employee.id,
        department_id=job.department_id,
        base_salary_snapshot=employee.base_salary
    )
    db.add(employee_payroll)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()

        query = select(EmployeePayroll.id).where(
            EmployeePayroll.payroll_period_id == payroll_period_id,
            EmployeePayroll.employee_id == data.employee_id
        )
        if db.scalar(query) is not None:
            raise HTTPException(
                status_code=409, detail="Employee payroll already exists for this period"
            ) from None
        raise

    db.refresh(employee_payroll)
    return employee_payroll
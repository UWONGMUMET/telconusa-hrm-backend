from datetime import datetime, UTC
from decimal import Decimal
from fastapi import HTTPException
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from modules.payroll.models import (
    PayrollPeriod, 
    EmployeePayroll, 
    SalaryComponent, 
    PayrollDetail,
    PayrollApproval,
    SalaryDisbursement,
    Payslip,
    PayrollCostSummary
)
from modules.payroll.schemas import (
    PayrollPeriodCreate, 
    EmployeePayrollCreate, 
    SalaryComponentCreate,
    PayrollDetailCreate,
    PayrollApprovalCreate,
    SalaryDisbursementCreate,
    PayslipCreate
)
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

def list_salary_components(db: Session) -> list[SalaryComponent]:
    query = select(SalaryComponent).order_by(SalaryComponent.code)
    salary_components = db.scalars(query)
    return list(salary_components)

def create_salary_component(db: Session, data: SalaryComponentCreate) -> SalaryComponent:
    code = data.code.upper()
    salary_component = SalaryComponent(
        code=code,
        name=data.name,
        component_type=data.component_type,
        source=data.source
    )
    db.add(salary_component)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()

        query = select(SalaryComponent.id).where(
            SalaryComponent.code == code
        )
        if db.scalar(query) is not None:
            raise HTTPException(
                status_code=409, detail="Salary component code already exists"
            ) from None
        raise

    db.refresh(salary_component)
    return salary_component

def list_payroll_details(db: Session, payroll_period_id: int, employee_payroll_id: int) -> list[PayrollDetail]:
    employee_payroll = db.get(EmployeePayroll, employee_payroll_id)
    if employee_payroll is None or employee_payroll.payroll_period_id != payroll_period_id:
        raise HTTPException(status_code=404, detail="Employee payroll not found")

    query = select(PayrollDetail).where(
        PayrollDetail.employee_payroll_id == employee_payroll_id
    ).order_by(PayrollDetail.id)
    payroll_details = db.scalars(query)
    return list(payroll_details)

def create_payroll_detail(
    db: Session,
    payroll_period_id: int,
    employee_payroll_id: int,
    data: PayrollDetailCreate
) -> PayrollDetail:
    payroll_period = db.get(PayrollPeriod, payroll_period_id, with_for_update=True)
    if payroll_period is None:
        raise HTTPException(status_code=404, detail="Payroll period not found")

    employee_payroll = db.get(EmployeePayroll, employee_payroll_id)
    if employee_payroll is None or employee_payroll.payroll_period_id != payroll_period_id:
        raise HTTPException(status_code=404, detail="Employee payroll not found")
    if payroll_period.status != "draft" or payroll_period.locked_at is not None:
        raise HTTPException(status_code=409, detail="Payroll period is not editable")
    if employee_payroll.calculation_status != "draft":
        raise HTTPException(status_code=409, detail="Employee payroll is not editable")

    salary_component = db.get(SalaryComponent, data.salary_component_id)
    if salary_component is None:
        raise HTTPException(status_code=404, detail="Salary component not found")

    payroll_detail = PayrollDetail(
        employee_payroll_id=employee_payroll_id,
        salary_component_id=salary_component.id,
        amount=data.amount,
        calculation_base=data.calculation_base,
        rate=data.rate,
        external_source_reference=data.external_source_reference
    )
    db.add(payroll_detail)
    db.commit()
    db.refresh(payroll_detail)
    return payroll_detail

def calculate_payroll_period(db: Session, payroll_period_id: int, employee_id: str) -> PayrollPeriod:
    period = db.get(PayrollPeriod, payroll_period_id, with_for_update=True)
    if period is None:
        raise HTTPException(status_code=404, detail="Payroll period not found")
    if period.created_by_id != employee_id:
        raise HTTPException(
            status_code=403, detail="Onlt the period creator can calculate payroll"
        )
    if period.status != "draft" or period.locked_at is not None:
        raise HTTPException(status_code=409, detail="Payroll period is not editable")

    employee_payrolls = list_employee_payrolls(db, payroll_period_id)
    if not employee_payrolls:
        raise HTTPException(status_code=409, detail="Payroll period has no employees")

    query = (
        select(
            PayrollDetail.employee_payroll_id,
            SalaryComponent.component_type,
            func.sum(PayrollDetail.amount)
        )
        .join(SalaryComponent, SalaryComponent.id == PayrollDetail.salary_component_id)
        .join(EmployeePayroll, EmployeePayroll.id == PayrollDetail.employee_payroll_id)
        .where(EmployeePayroll.payroll_period_id == payroll_period_id)
        .group_by(PayrollDetail.employee_payroll_id, SalaryComponent.component_type)
    )

    totals = {payroll.id: {} for payroll in employee_payrolls}
    for payroll_id, component_type, amount in db.execute(query):
        totals[payroll_id][component_type] = amount

    if any(not amounts for amounts in totals.values()):
        raise HTTPException(
            status_code=409, detail="Every employee payroll must have details"
        )

    zero = Decimal("0")
    for payroll in employee_payrolls:
        amounts = totals[payroll.id]
        payroll.total_earnings = amounts.get("earning", zero)
        payroll.total_deductions = amounts.get("deduction", zero)
        payroll.total_employer_cost = amounts.get("employer_cost", zero)
        payroll.net_salary = payroll.total_earnings - payroll.total_deductions
        payroll.calculation_status = "calculated"

    period.status = "calculated"
    period.locked_at = datetime.now(UTC)

    db.commit()
    db.refresh(period)
    return period

def list_payroll_approvals(db: Session, payroll_period_id: int) -> list[PayrollApproval]:
    if db.get(PayrollPeriod, payroll_period_id) is None:
        raise HTTPException(status_code=404, detail="Payroll period not found")

    query = select(PayrollApproval).where(
        PayrollApproval.payroll_period_id == payroll_period_id
    ).order_by(PayrollApproval.id)

    approvals = db.scalars(query)
    return list(approvals)

def decide_payroll_period(
    db: Session,
    payroll_period_id: int,
    approver_id: str,
    data: PayrollApprovalCreate
) -> PayrollApproval:
    period = db.get(PayrollPeriod, payroll_period_id, with_for_update=True)
    if period is None:
        raise HTTPException(status_code=404, detail="Payroll period not found")

    if period.created_by_id == approver_id:
        raise HTTPException(
            status_code=403, detail="The payroll calculator cannot review this period"
        )

    if period.status != "calculated":
        raise HTTPException(status_code=409, detail="Payroll period is not ready for review")

    approval = PayrollApproval(
        payroll_period_id=period.id,
        approver_id=approver_id,
        decision=data.decision,
        decided_at=datetime.now(UTC),
        notes=data.notes
    )
    period.status = data.decision

    db.add(approval)
    db.commit()
    db.refresh(approval)
    return approval

def list_salary_disbursements(db: Session, payroll_period_id: int) -> list[SalaryDisbursement]:
    period = db.get(PayrollPeriod, payroll_period_id)
    if period is None:
        raise HTTPException(status_code=404, detail="Payroll period not found")

    query = select(SalaryDisbursement).join(
        EmployeePayroll, EmployeePayroll.id == SalaryDisbursement.employee_payroll_id
    ).where(
        EmployeePayroll.payroll_period_id == payroll_period_id
    ).order_by(SalaryDisbursement.id)
    disbursement = db.scalars(query)
    return list(disbursement)

def create_salary_disbursement(db: Session, payroll_period_id: int, data: SalaryDisbursementCreate) -> SalaryDisbursement:
    period = db.get(PayrollPeriod, payroll_period_id, with_for_update=True)
    if period is None:
        raise HTTPException(status_code=404, detail="Payroll period not found")
    if period.status != "approved":
        raise HTTPException(status_code=409, detail="Payroll period must be approved")
    
    employee_payroll = db.get(EmployeePayroll, data.employee_payroll_id)
    if employee_payroll is None or employee_payroll.payroll_period_id != payroll_period_id:
        raise HTTPException(status_code=404, detail="Employee payroll not found")

    disbursement = SalaryDisbursement(
        employee_payroll_id=employee_payroll.id,
        notes=data.notes
    )
    db.add(disbursement)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()

        query = select(SalaryDisbursement.id).where(
            SalaryDisbursement.employee_payroll_id == data.employee_payroll_id
        )
        if db.scalar(query) is not None:
            raise HTTPException(
                status_code=409, detail="Salary disbursement already exists"
            ) from None
        raise

    db.refresh(disbursement)
    return disbursement

def list_payslips(db: Session, payroll_period_id: int) -> list[Payslip]:
    if db.get(PayrollPeriod, payroll_period_id) is None:
        raise HTTPException(status_code=404, detail="Payroll period not found")

    query = (
        select(Payslip)
        .join(EmployeePayroll, EmployeePayroll.id == Payslip.employee_payroll_id)
        .where(EmployeePayroll.payroll_period_id == payroll_period_id)
        .order_by(Payslip.id)
    )
    payslips = db.scalars(query)
    return list(payslips)

def create_payslip(db: Session, payroll_period_id: int, data: PayslipCreate) -> Payslip:
    period = db.get(PayrollPeriod, payroll_period_id, with_for_update=True)
    if period is None:
        raise HTTPException(status_code=404, detail="Payroll period not found")
    if period.status != "approved":
        raise HTTPException(status_code=409, detail="Payroll period must be approved")

    employee_payroll = db.get(EmployeePayroll, data.employee_payroll_id)
    if employee_payroll is None or employee_payroll.payroll_period_id != payroll_period_id:
        raise HTTPException(status_code=404, detail="Employee payroll not found")

    query = select(Payslip.id).where(
        Payslip.employee_payroll_id == employee_payroll.id
    )
    if db.scalar(query) is not None:
        raise HTTPException(status_code=409, detail="Payslip already exists")

    payslip = Payslip(
        employee_payroll_id=employee_payroll.id,
        slip_number=f"PAYSLIP-{employee_payroll.id:06d}",
        document_url=data.document_url
    )
    db.add(payslip)
    db.commit()
    db.refresh(payslip)
    return payslip

def publish_payslip(db: Session, payroll_period_id: int, payslip_id: int) -> Payslip:
    query = select(Payslip).join(
        EmployeePayroll, EmployeePayroll.id == Payslip.employee_payroll_id
        ).where(
            Payslip.id == payslip_id,
            EmployeePayroll.payroll_period_id == payroll_period_id
        ).with_for_update(of=Payslip)
    
    payslip = db.scalar(query)
    if payslip is None:
        raise HTTPException(status_code=404, detail="Payslip not found")
    if payslip.status != "draft":
        raise HTTPException(status_code=409, detail="Payslip is not a draft")

    query = select(SalaryDisbursement).where(
        SalaryDisbursement.employee_payroll_id == payslip.employee_payroll_id
    )
    disbursement = db.scalar(query)
    if disbursement is None or disbursement.status != "paid":
        raise HTTPException(
            status_code=409, detail="Salary disbursement must be paid"
        )

    payslip.status = "published"
    payslip.issued_at = datetime.now(UTC)

    db.commit()
    db.refresh(payslip)
    return payslip

def list_payroll_cost_summaries(db: Session, payroll_period_id: int) -> list[PayrollCostSummary]:
    if db.get(PayrollPeriod, payroll_period_id) is None:
        raise HTTPException(status_code=404, detail="Payroll period not found")

    query = select(PayrollCostSummary).where(
        PayrollCostSummary.payroll_period_id == payroll_period_id
    ).order_by(PayrollCostSummary.department_id)

    summaries = db.scalars(query)
    return list(summaries)

def generate_payroll_cost_summaries(db: Session, payroll_period_id: int) -> list[PayrollCostSummary]:
    period = db.get(PayrollPeriod, payroll_period_id, with_for_update=True)
    if period is None:
        raise HTTPException(status_code=404, detail="Payroll period not found")
    if period.status != "approved":
        raise HTTPException(status_code=409, detail="Payroll period must be approved")

    payrolls = list_employee_payrolls(db, payroll_period_id)
    if not payrolls or any(payroll.calculation_status != "calculated" for payroll in payrolls):
        raise HTTPException(
            status_code=409, detail="Employee payrolls must be calculated"
        )

    query = (
        select(
            EmployeePayroll.department_id,
            func.sum(EmployeePayroll.total_earnings),
            func.sum(EmployeePayroll.total_employer_cost)
        ).where(
            EmployeePayroll.payroll_period_id == payroll_period_id
        ).group_by(EmployeePayroll.department_id)
    )
    department_totals = db.execute(query).all()

    existing_departments = {
        summary.department_id
        for summary in list_payroll_cost_summaries(db, payroll_period_id)
    }

    for department_id, gross_salary, employer_cost in department_totals:
        if department_id in existing_departments:
            continue

        summary = PayrollCostSummary(
            payroll_period_id=payroll_period_id,
            department_id=department_id,
            total_gross_salary=gross_salary,
            total_employer_cost=employer_cost,
            total_payroll_cost=gross_salary + employer_cost
        )
        db.add(summary)

    db.commit()
    return list_payroll_cost_summaries(db, payroll_period_id)
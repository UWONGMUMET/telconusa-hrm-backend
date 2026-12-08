from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from modules.certificates.models import Certificate
from modules.certificates.schemas import CertificateCreate
from modules.employees.models import Employee

def list_certificates(db: Session, employee_id: str) -> list[Certificate]:
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")

    query = select(Certificate).where(
        Certificate.employee_id == employee_id
    ).order_by(
        Certificate.issue_date,
        Certificate.id
    )
    certificates = db.scalars(query)
    return list(certificates)

def create_certificate(db: Session, employee_id: str, data: CertificateCreate) -> Certificate:
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")

    certificate = Certificate(
        employee_id=employee_id,
        name=data.name,
        certificate_number=data.certificate_number,
        issue_date=data.issue_date,
        expiry_date=data.expiry_date,
        document_url=data.document_url
    )
    db.add(certificate)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()

        query = select(Certificate.id).where(
            Certificate.certificate_number == data.certificate_number
        )
        if db.scalar(query) is not None:
            raise HTTPException(
                status_code=400, detail="Certificate number already exists"
            ) from None
        raise
    db.refresh(certificate)
    return certificate
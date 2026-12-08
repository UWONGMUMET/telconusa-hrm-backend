from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.auth.authorization import require_hr_manager
from db.session import get_db
from modules.certificates import services
from modules.certificates.schemas import CertificateCreate, CertificateRead

router = APIRouter(
    prefix="/employees/{employee_id}/certificates",
    tags=["certificates"],
    dependencies=[Depends(require_hr_manager)]
)
Database = Annotated[Session, Depends(get_db)]

@router.get("", response_model=list[CertificateRead])
def list_certificates(employee_id: str, db: Database):
    return services.list_certificates(db, employee_id)

@router.post("", response_model=CertificateRead, status_code=201)
def create_certificate(employee_id: str, data: CertificateCreate, db: Database):
    return services.create_certificate(db, employee_id, data)
from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.auth.authorization import require_hr_manager
from db.session import get_db
from modules.access.models import User
from modules.performance import services
from modules.performance.schemas import PerformanceReviewCreate, PerformanceReviewRead

router = APIRouter(
    prefix="/employees/{employee_id}/performance-reviews",
    tags=["performance"]
)

Database = Annotated[Session, Depends(get_db)]
HRManager = Annotated[User, Depends(require_hr_manager)]

@router.get(
    "",
    response_model=list[PerformanceReviewRead],
    dependencies=[Depends(require_hr_manager)]
)
def list_performance_reviews(employee_id: str, db: Database):
    return services.list_performance_reviews(db, employee_id)

@router.post("", response_model=PerformanceReviewRead, status_code=201)
def create_performance_review(
    employee_id: str,
    data: PerformanceReviewCreate,
    db: Database,
    current_user: HRManager
):
    return services.create_performance_review(
        db, employee_id, current_user.employee_id, data
    )
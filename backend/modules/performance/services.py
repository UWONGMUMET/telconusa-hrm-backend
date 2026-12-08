from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from modules.performance.models import PerformanceReview
from modules.performance.schemas import PerformanceReviewCreate
from modules.employees.models import Employee

def list_performance_reviews(db: Session, employee_id: str) -> list[PerformanceReview]:
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")

    query = select(PerformanceReview).where(
        PerformanceReview.employee_id == employee_id
    ).order_by(
        PerformanceReview.year,
        PerformanceReview.quarter,
        PerformanceReview.id
    )
    performance_reviews = db.scalars(query)
    return list(performance_reviews)

def create_performance_review(
    db: Session, employee_id: str, reviewer_id: str, data: PerformanceReviewCreate
) -> PerformanceReview:
    employee = db.get(Employee, employee_id)
    if employee_id is None:
        raise HTTPException(status_code=404, detail="Employee not found")

    performance_review = PerformanceReview(
        employee_id=employee_id,
        reviewer_id=reviewer_id,
        year=data.year,
        quarter=data.quarter,
        kpi_score=data.kpi_score,
        behavior_score=data.behavior_score,
        attendance_score=data.attendance_score,
        final_score=data.final_score
    )
    db.add(performance_review)
    db.commit()
    db.refresh(performance_review)
    return performance_review
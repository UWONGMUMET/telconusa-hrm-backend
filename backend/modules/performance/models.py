from decimal import Decimal
from sqlalchemy import ForeignKey, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column
from db.base import Base

class PerformanceReview(Base):
    __tablename__ = "performance_reviews"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[str] = mapped_column(ForeignKey("employees.id"))
    reviewer_id: Mapped[str] = mapped_column(ForeignKey("employees.id"))
    year: Mapped[int]
    quarter: Mapped[int]
    kpi_score: Mapped[Decimal] = mapped_column(Numeric)
    behavior_score: Mapped[Decimal] = mapped_column(Numeric)
    attendance_score: Mapped[Decimal] = mapped_column(Numeric)
    final_score: Mapped[Decimal] = mapped_column(Numeric)
    kpi_source: Mapped[str] = mapped_column(Text, default="manual")
    external_kpi_reference: Mapped[str | None] = mapped_column(Text)

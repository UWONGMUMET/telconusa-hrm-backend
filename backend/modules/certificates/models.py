from datetime import date
from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column
from db.base import Base

class Certificate(Base):
    __tablename__ = "certificates"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[str] = mapped_column(ForeignKey("employees.id"))
    name: Mapped[str] = mapped_column(Text)
    certificate_number: Mapped[str] = mapped_column(Text, unique=True)
    issue_date: Mapped[date]
    expiry_date: Mapped[date]
    document_url: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, default="active")
# pyrefly: ignore [missing-import]
import enum
# pyrefly: ignore [missing-import]
from sqlalchemy import Integer, String, Enum, ForeignKey
# pyrefly: ignore [missing-import]
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class StudentStatus(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    GRADUATED = "graduated"
    SUSPENDED = "suspended"


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(
        Enum(StudentStatus), nullable=True, default=StudentStatus.ACTIVE
    )
    department_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("departments.id"), nullable=True
    )

    # Relationships
    department = relationship("Department", back_populates="students")
    courses = relationship(
        "Course",
        secondary="student_course",
        back_populates="students",
    )
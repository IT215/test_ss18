# pyrefly: ignore [missing-import]
from sqlalchemy import Column, Table, Integer, ForeignKey

from .base import Base

student_course = Table(
    "student_course",
    Base.metadata,
    Column("student_id", Integer, ForeignKey("students.id"), primary_key=True),
    Column("course_id", Integer, ForeignKey("courses.id"), primary_key=True),
)

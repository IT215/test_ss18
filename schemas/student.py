from pydantic import BaseModel
from typing import Optional

from models.student import StudentStatus


class StudentCreate(BaseModel):
    full_name: str
    status: Optional[StudentStatus] = StudentStatus.ACTIVE
    department_id: Optional[int] = None


class StudentUpdate(BaseModel):
    full_name: Optional[str] = None
    status: Optional[StudentStatus] = None
    department_id: Optional[int] = None


class StudentResponse(BaseModel):
    id: int
    full_name: str
    status: Optional[StudentStatus] = None
    department_id: Optional[int] = None

    class Config:
        from_attributes = True

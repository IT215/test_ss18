from typing import List

from fastapi import APIRouter, Depends
# pyrefly: ignore [missing-import]
from sqlalchemy.orm import Session

from services.database import get_db
from schemas.student import StudentCreate, StudentUpdate, StudentResponse
from services.student import (
    create_student,
    get_student,
    get_students,
    update_student,
    delete_student,
)

router = APIRouter(prefix="/students", tags=["Students"])


@router.post("/", response_model=StudentResponse, status_code=201)
def create(student_data: StudentCreate, db: Session = Depends(get_db)):
    return create_student(db, student_data)


@router.get("/", response_model=List[StudentResponse])
def read_all(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_students(db, skip=skip, limit=limit)


@router.get("/{student_id}", response_model=StudentResponse)
def read_one(student_id: int, db: Session = Depends(get_db)):
    return get_student(db, student_id)


@router.put("/{student_id}", response_model=StudentResponse)
def update(student_id: int, student_data: StudentUpdate, db: Session = Depends(get_db)):
    return update_student(db, student_id, student_data)


@router.delete("/{student_id}", response_model=StudentResponse)
def delete(student_id: int, db: Session = Depends(get_db)):
    return delete_student(db, student_id)

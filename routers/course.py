# pyrefly: ignore [missing-import]
from typing import List

from fastapi import APIRouter, Depends
# pyrefly: ignore [missing-import]
from sqlalchemy.orm import Session

from services.database import get_db
from schemas.course import CourseCreate, CourseUpdate, CourseResponse
from services.course import (
    create_course,
    get_course,
    get_courses,
    update_course,
    delete_course,
)

router = APIRouter(prefix="/courses", tags=["Courses"])


@router.post("/", response_model=CourseResponse, status_code=201)
def create(course_data: CourseCreate, db: Session = Depends(get_db)):
    return create_course(db, course_data)


@router.get("/", response_model=List[CourseResponse])
def read_all(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_courses(db, skip=skip, limit=limit)


@router.get("/{course_id}", response_model=CourseResponse)
def read_one(course_id: int, db: Session = Depends(get_db)):
    return get_course(db, course_id)


@router.put("/{course_id}", response_model=CourseResponse)
def update(course_id: int, course_data: CourseUpdate, db: Session = Depends(get_db)):
    return update_course(db, course_id, course_data)


@router.delete("/{course_id}", response_model=CourseResponse)
def delete(course_id: int, db: Session = Depends(get_db)):
    return delete_course(db, course_id)

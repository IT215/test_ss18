# pyrefly: ignore [missing-import]
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from models.course import Course
from schemas.course import CourseCreate, CourseUpdate


def create_course(db: Session, course_data: CourseCreate):
    try:
        course = Course(**course_data.model_dump())
        db.add(course)
        db.flush()
        db.refresh(course)
        return course
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


def get_course(db: Session, course_id: int):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Course with id {course_id} not found",
        )
    return course


def get_courses(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Course).offset(skip).limit(limit).all()


def update_course(db: Session, course_id: int, course_data: CourseUpdate):
    course = get_course(db, course_id)
    update_data = course_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(course, key, value)
    db.flush()
    db.refresh(course)
    return course


def delete_course(db: Session, course_id: int):
    course = get_course(db, course_id)
    db.delete(course)
    db.flush()
    return course

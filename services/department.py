# pyrefly: ignore [missing-import]
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from models.department import Department
from schemas.department import DepartmentCreate, DepartmentUpdate


def create_department(db: Session, department_data: DepartmentCreate):
    try:
        department = Department(**department_data.model_dump())
        db.add(department)
        db.flush()
        db.refresh(department)
        return department
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


def get_department(db: Session, department_id: int):
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Department with id {department_id} not found",
        )
    return department


def get_departments(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Department).offset(skip).limit(limit).all()


def update_department(db: Session, department_id: int, department_data: DepartmentUpdate):
    department = get_department(db, department_id)
    update_data = department_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(department, key, value)
    db.flush()
    db.refresh(department)
    return department


def delete_department(db: Session, department_id: int):
    department = get_department(db, department_id)
    db.delete(department)
    db.flush()
    return department

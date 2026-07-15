from typing import List

from fastapi import APIRouter, Depends
# pyrefly: ignore [missing-import]
from sqlalchemy.orm import Session

from services.database import get_db
from schemas.department import DepartmentCreate, DepartmentUpdate, DepartmentResponse
from services.department import (
    create_department,
    get_department,
    get_departments,
    update_department,
    delete_department,
)

router = APIRouter(prefix="/departments", tags=["Departments"])


@router.post("/", response_model=DepartmentResponse, status_code=201)
def create(department_data: DepartmentCreate, db: Session = Depends(get_db)):
    return create_department(db, department_data)


@router.get("/", response_model=List[DepartmentResponse])
def read_all(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_departments(db, skip=skip, limit=limit)


@router.get("/{department_id}", response_model=DepartmentResponse)
def read_one(department_id: int, db: Session = Depends(get_db)):
    return get_department(db, department_id)


@router.put("/{department_id}", response_model=DepartmentResponse)
def update(department_id: int, department_data: DepartmentUpdate, db: Session = Depends(get_db)):
    return update_department(db, department_id, department_data)


@router.delete("/{department_id}", response_model=DepartmentResponse)
def delete(department_id: int, db: Session = Depends(get_db)):
    return delete_department(db, department_id)

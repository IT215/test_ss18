from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import all models so they are registered with Base.metadata
import models  # noqa: F401
from services.database import create_tables
from routers.student import router as student_router
from routers.department import router as department_router
from routers.course import router as course_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create all tables
    create_tables()
    yield
    # Shutdown: cleanup if needed


app = FastAPI(
    title="Student Management API",
    description="API quản lý sinh viên, khoa và môn học",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(student_router)
app.include_router(department_router)
app.include_router(course_router)


@app.get("/")
def root():
    return {"message": "Student Management API is running"}

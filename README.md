# Student Management API - Giải thích chi tiết

## Mục lục

1. [Tổng quan dự án](#1-tổng-quan-dự-án)
2. [Các lý thuyết và khái niệm được sử dụng](#2-các-lý-thuyết-và-khái-niệm-được-sử-dụng)
3. [Cấu trúc thư mục](#3-cấu-trúc-thư-mục)
4. [Cách cài đặt và chạy](#4-cách-cài-đặt-và-chạy)
5. [Giải thích từng file code](#5-giải-thích-từng-file-code)
6. [Sơ đồ quan hệ giữa các bảng](#6-sơ-đồ-quan-hệ-giữa-các-bảng)
7. [Luồng hoạt động của API](#7-luồng-hoạt-động-của-api)

---

## 1. Tổng quan dự án

Đây là một **REST API** quản lý sinh viên, được xây dựng bằng **FastAPI** (Python) kết hợp **SQLAlchemy ORM** để tương tác với cơ sở dữ liệu **MySQL**. API cung cấp các thao tác **CRUD** (Create, Read, Update, Delete) cho 3 đối tượng:

- **Student** (Sinh viên)
- **Department** (Khoa)
- **Course** (Môn học)

---

## 2. Các lý thuyết và khái niệm được sử dụng

### 2.1. REST API (Representational State Transfer)

REST là một kiến trúc thiết kế API dựa trên giao thức HTTP. Các nguyên tắc chính:

| Phương thức HTTP | Ý nghĩa   | Ví dụ trong project             |
| ---------------- | ---------- | ------------------------------- |
| `GET`            | Đọc dữ liệu | `GET /students/` - Lấy danh sách sinh viên |
| `POST`           | Tạo mới    | `POST /students/` - Tạo sinh viên mới |
| `PUT`            | Cập nhật   | `PUT /students/{id}` - Sửa thông tin sinh viên |
| `DELETE`         | Xóa        | `DELETE /students/{id}` - Xóa sinh viên |

### 2.2. ORM (Object-Relational Mapping)

ORM là kỹ thuật **ánh xạ (mapping)** giữa các đối tượng (class) trong code Python với các bảng (table) trong cơ sở dữ liệu quan hệ. Thay vì viết SQL thuần, ta thao tác với database thông qua các đối tượng Python.

**Ví dụ so sánh:**

```sql
-- SQL thuần
INSERT INTO students (full_name, status) VALUES ('Nguyen Van A', 'active');
```

```python
# ORM (SQLAlchemy)
student = Student(full_name="Nguyen Van A", status=StudentStatus.ACTIVE)
db.add(student)
```

**Thư viện sử dụng:** SQLAlchemy — ORM phổ biến nhất của Python.

### 2.3. MVC Pattern (Model - View - Controller)

Dự án áp dụng biến thể của mô hình MVC, cụ thể là **kiến trúc 3 lớp (3-Layer Architecture)**:

| Lớp | Thư mục | Vai trò |
|-----|---------|---------|
| **Model** | `models/` | Định nghĩa cấu trúc bảng trong database |
| **Service (Controller)** | `services/` | Chứa logic nghiệp vụ (business logic) |
| **Router (View/API)** | `routers/` | Định nghĩa các endpoint API, nhận request và trả response |
| **Schema** | `schemas/` | Định nghĩa cấu trúc dữ liệu đầu vào/đầu ra (DTO) |

### 2.4. Dependency Injection (DI)

Dependency Injection là kỹ thuật "tiêm" các phụ thuộc (dependency) vào hàm thay vì tạo trực tiếp bên trong hàm. FastAPI hỗ trợ DI qua `Depends()`.

```python
# db không được tạo bên trong hàm, mà được "tiêm" vào qua Depends(get_db)
def create(student_data: StudentCreate, db: Session = Depends(get_db)):
    return create_student(db, student_data)
```

**Lợi ích:** Dễ kiểm thử (test), dễ thay đổi, tách biệt trách nhiệm.

### 2.5. Pydantic & Data Validation

**Pydantic** là thư viện kiểm tra và xác thực dữ liệu (validation) tự động. Khi client gửi JSON lên API, Pydantic sẽ:
- Kiểm tra kiểu dữ liệu (type checking)
- Kiểm tra các trường bắt buộc
- Tự động chuyển đổi kiểu dữ liệu nếu có thể
- Trả lỗi 422 nếu dữ liệu không hợp lệ

### 2.6. Quan hệ trong cơ sở dữ liệu (Database Relationships)

Dự án sử dụng 2 loại quan hệ:

- **One-to-Many (1-N):** Một Khoa (`Department`) có nhiều Sinh viên (`Student`). Mỗi sinh viên chỉ thuộc 1 khoa.
- **Many-to-Many (N-N):** Một Sinh viên có thể đăng ký nhiều Môn học, và một Môn học có thể có nhiều Sinh viên. Quan hệ này cần một **bảng trung gian** (association table) là `student_course`.

### 2.7. CORS (Cross-Origin Resource Sharing)

CORS là cơ chế cho phép một web app tại domain A gửi request đến API tại domain B. Trong project, CORS được cấu hình để cho phép mọi origin (`"*"`), phục vụ việc phát triển (development).

---

## 3. Cấu trúc thư mục

```
SS18/
├── models/                # Lớp Model - Định nghĩa cấu trúc database
│   ├── __init__.py        # Export tất cả models
│   ├── base.py            # Lớp Base cho tất cả models
│   ├── associations.py    # Bảng trung gian cho quan hệ N-N
│   ├── student.py         # Model sinh viên
│   ├── course.py          # Model môn học
│   └── department.py      # Model khoa
│
├── schemas/               # Lớp Schema - Định nghĩa dữ liệu đầu vào/đầu ra
│   ├── __init__.py
│   ├── student.py         # Schema cho Student
│   ├── course.py          # Schema cho Course
│   └── department.py      # Schema cho Department
│
├── services/              # Lớp Service - Logic nghiệp vụ + cấu hình
│   ├── main.py            # Điểm khởi chạy ứng dụng FastAPI
│   ├── database.py        # Cấu hình kết nối database
│   ├── student.py         # Service xử lý nghiệp vụ sinh viên
│   ├── course.py          # Service xử lý nghiệp vụ môn học
│   └── department.py      # Service xử lý nghiệp vụ khoa
│
├── routers/               # Lớp Router - Định nghĩa API endpoints
│   ├── __init__.py
│   ├── student.py         # Các endpoint API cho sinh viên
│   ├── course.py          # Các endpoint API cho môn học
│   └── department.py      # Các endpoint API cho khoa
│
└── README.md              # File hướng dẫn này
```

---

## 4. Cách cài đặt và chạy

### 4.1. Cài đặt thư viện

```bash
pip install sqlalchemy sqlalchemy-utils fastapi uvicorn pymysql
```

| Thư viện | Chức năng |
|----------|-----------|
| `sqlalchemy` | ORM để tương tác với database |
| `sqlalchemy-utils` | Tiện ích bổ sung (tự tạo database nếu chưa tồn tại) |
| `fastapi` | Framework xây dựng REST API |
| `uvicorn` | ASGI server để chạy ứng dụng FastAPI |
| `pymysql` | Driver kết nối Python với MySQL |

### 4.2. Chạy ứng dụng

```bash
uvicorn services.main:app --reload
```

- `services.main` → module `main.py` trong thư mục `services/`
- `app` → biến app (instance FastAPI) trong file `main.py`
- `--reload` → tự khởi động lại khi thay đổi code (chỉ dùng khi phát triển)

### 4.3. Truy cập API docs

Sau khi chạy, mở trình duyệt tại:

- **Swagger UI:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc:** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 5. Giải thích từng file code

---

### 5.1. `models/base.py` — Lớp cơ sở cho tất cả Model

```python
from sqlalchemy.orm import DeclarativeBase
# Import DeclarativeBase từ SQLAlchemy ORM.
# DeclarativeBase là lớp cơ sở mới (từ SQLAlchemy 2.0) để khai báo model.


class Base(DeclarativeBase):
    pass
# Tạo lớp Base kế thừa từ DeclarativeBase.
# Tất cả model (Student, Course, Department) sẽ kế thừa từ lớp Base này.
# Base.metadata sẽ lưu trữ thông tin về tất cả các bảng đã khai báo.
# "pass" nghĩa là lớp này không thêm gì, chỉ đóng vai trò lớp cha chung.
```

**Lý do:** Mọi model đều cần kế thừa từ cùng một `Base` để SQLAlchemy biết chúng thuộc cùng một cơ sở dữ liệu và có thể tạo tất cả bảng cùng lúc qua `Base.metadata.create_all()`.

---

### 5.2. `models/associations.py` — Bảng trung gian (Association Table)

```python
from sqlalchemy import Column, Table, Integer, ForeignKey
# - Column: đại diện cho một cột trong bảng
# - Table: dùng để tạo bảng mà KHÔNG cần class (dùng cho bảng trung gian)
# - Integer: kiểu số nguyên
# - ForeignKey: khóa ngoại, liên kết đến bảng khác

from .base import Base
# Import Base để truy cập Base.metadata (nơi đăng ký bảng)

student_course = Table(
    "student_course",            # Tên bảng trong database
    Base.metadata,               # Đăng ký bảng vào metadata của Base
    Column("student_id", Integer, ForeignKey("students.id"), primary_key=True),
    # Cột student_id: kiểu Integer, là khóa ngoại trỏ đến bảng students.id
    # primary_key=True: cùng với course_id tạo thành khóa chính kép (composite PK)
    Column("course_id", Integer, ForeignKey("courses.id"), primary_key=True),
    # Cột course_id: kiểu Integer, là khóa ngoại trỏ đến bảng courses.id
    # primary_key=True: cùng với student_id tạo thành khóa chính kép
)
```

**Giải thích:** Bảng `student_course` là **bảng trung gian** (junction/association table) để thể hiện quan hệ **nhiều-nhiều (N-N)** giữa Student và Course. Bảng này không cần class ORM riêng vì nó chỉ chứa 2 cột khóa ngoại, không có logic nghiệp vụ.

**Khóa chính kép (Composite Primary Key):** Cặp `(student_id, course_id)` là khóa chính, nghĩa là một sinh viên chỉ đăng ký một môn học **một lần duy nhất**.

---

### 5.3. `models/student.py` — Model Sinh viên

```python
import enum
# Module enum của Python, dùng để tạo kiểu liệt kê (enumeration).

from sqlalchemy import Integer, String, Enum, ForeignKey
# - Integer, String: kiểu dữ liệu cột
# - Enum: kiểu enum trong database (giới hạn giá trị cho phép)
# - ForeignKey: khóa ngoại

from sqlalchemy.orm import Mapped, mapped_column, relationship
# - Mapped[type]: khai báo kiểu dữ liệu cho cột theo cú pháp mới (SQLAlchemy 2.0)
# - mapped_column(): thay thế Column() cũ, dùng cùng Mapped
# - relationship(): thiết lập quan hệ giữa các model


from .base import Base
# Import lớp Base


class StudentStatus(enum.Enum):
    ACTIVE = "active"           # Đang học
    INACTIVE = "inactive"       # Ngừng học
    GRADUATED = "graduated"     # Đã tốt nghiệp
    SUSPENDED = "suspended"     # Bị đình chỉ
# Đây là Python Enum, định nghĩa các trạng thái hợp lệ của sinh viên.
# Khi lưu vào database, giá trị sẽ là chuỗi: "active", "inactive",...


class Student(Base):
    __tablename__ = "students"
    # Tên bảng trong database là "students"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    # Cột id: kiểu int, là khóa chính (primary key), tự tăng (autoincrement)

    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    # Cột full_name: kiểu chuỗi tối đa 255 ký tự, không được để trống

    status: Mapped[str] = mapped_column(
        Enum(StudentStatus), nullable=True, default=StudentStatus.ACTIVE
    )
    # Cột status: kiểu Enum(StudentStatus), cho phép NULL
    # Giá trị mặc định là ACTIVE nếu không truyền vào

    department_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("departments.id"), nullable=True
    )
    # Cột department_id: khóa ngoại trỏ đến bảng departments.id
    # nullable=True: sinh viên có thể chưa thuộc khoa nào

    # Relationships (Quan hệ)
    department = relationship("Department", back_populates="students")
    # Quan hệ Many-to-One: Nhiều sinh viên thuộc 1 khoa
    # "Department": tên class model liên kết
    # back_populates="students": đồng bộ 2 chiều với thuộc tính students trong Department

    courses = relationship(
        "Course",
        secondary="student_course",
        back_populates="students",
    )
    # Quan hệ Many-to-Many: Sinh viên ↔ Môn học
    # "Course": tên class model liên kết
    # secondary="student_course": tên bảng trung gian
    # back_populates="students": đồng bộ 2 chiều với thuộc tính students trong Course
```

---

### 5.4. `models/course.py` — Model Môn học

```python
from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class Course(Base):
    __tablename__ = "courses"
    # Tên bảng trong database là "courses"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    # Khóa chính, tự tăng

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    # Tên môn học, tối đa 255 ký tự, bắt buộc

    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    # Mã môn học, tối đa 50 ký tự, unique (không trùng), bắt buộc
    # Ví dụ: "IT001", "MATH101"

    credits: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    # Số tín chỉ, mặc định là 3

    # Relationship many-to-many with Student
    students = relationship(
        "Student",
        secondary="student_course",    # Bảng trung gian
        back_populates="courses",      # Đồng bộ với thuộc tính courses trong Student
    )
```

---

### 5.5. `models/department.py` — Model Khoa

```python
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class Department(Base):
    __tablename__ = "departments"
    # Tên bảng trong database

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    # Khóa chính

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    # Tên khoa

    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    # Mã khoa, ví dụ: "CNTT", "DTVT"

    # Relationship
    students = relationship("Student", back_populates="department")
    # Quan hệ One-to-Many: 1 khoa có nhiều sinh viên
    # back_populates="department": đồng bộ với thuộc tính department trong Student
```

---

### 5.6. `models/__init__.py` — File khởi tạo package models

```python
from .base import Base
from .student import Student, StudentStatus
from .department import Department
from .course import Course
from .associations import student_course
# Import tất cả model và bảng trung gian từ các module con

__all__ = ["Base", "Student", "StudentStatus", "Department", "Course", "student_course"]
# __all__ định nghĩa danh sách tên sẽ được export khi dùng "from models import *"
```

**Lý do:** File `__init__.py` đảm bảo rằng khi `import models` trong `main.py`, tất cả model sẽ được load, từ đó SQLAlchemy đăng ký tất cả bảng vào `Base.metadata` để có thể tạo bảng đầy đủ.

---

### 5.7. `schemas/student.py` — Schema dữ liệu Sinh viên

```python
from pydantic import BaseModel
# BaseModel của Pydantic: lớp cơ sở để tạo schema kiểm tra dữ liệu

from typing import Optional
# Optional[X] nghĩa là giá trị có thể là kiểu X hoặc None

from models.student import StudentStatus
# Import enum trạng thái sinh viên


class StudentCreate(BaseModel):
    # Schema cho việc TẠO MỚI sinh viên (dữ liệu đầu vào từ client)
    full_name: str                                        # Bắt buộc: tên sinh viên
    status: Optional[StudentStatus] = StudentStatus.ACTIVE # Tùy chọn: mặc định ACTIVE
    department_id: Optional[int] = None                   # Tùy chọn: mã khoa


class StudentUpdate(BaseModel):
    # Schema cho việc CẬP NHẬT sinh viên
    # Tất cả đều Optional vì khi update, chỉ gửi những trường cần thay đổi
    full_name: Optional[str] = None
    status: Optional[StudentStatus] = None
    department_id: Optional[int] = None


class StudentResponse(BaseModel):
    # Schema cho dữ liệu TRẢ VỀ (response) cho client
    id: int                                   # Luôn trả về id
    full_name: str
    status: Optional[StudentStatus] = None
    department_id: Optional[int] = None

    class Config:
        from_attributes = True
        # Cho phép Pydantic đọc dữ liệu từ thuộc tính của ORM object
        # (thay vì chỉ đọc từ dict). Cần thiết vì dữ liệu trả về là SQLAlchemy object.
```

**Tại sao cần cả 3 schema?**
- `StudentCreate`: Khi tạo mới, client không cần gửi `id` (database tự tạo).
- `StudentUpdate`: Khi cập nhật, mọi trường đều optional (chỉ gửi trường cần sửa).
- `StudentResponse`: Khi trả về, luôn bao gồm `id` và các thông tin cần thiết.

---

### 5.8. `schemas/course.py` — Schema dữ liệu Môn học

```python
from pydantic import BaseModel
from typing import Optional


class CourseCreate(BaseModel):
    name: str          # Tên môn học (bắt buộc)
    code: str          # Mã môn học (bắt buộc)
    credits: int = 3   # Số tín chỉ (mặc định 3)


class CourseUpdate(BaseModel):
    name: Optional[str] = None       # Tùy chọn khi cập nhật
    code: Optional[str] = None
    credits: Optional[int] = None


class CourseResponse(BaseModel):
    id: int
    name: str
    code: str
    credits: int

    class Config:
        from_attributes = True       # Cho phép đọc từ ORM object
```

---

### 5.9. `schemas/department.py` — Schema dữ liệu Khoa

```python
from pydantic import BaseModel
from typing import Optional


class DepartmentCreate(BaseModel):
    name: str      # Tên khoa (bắt buộc)
    code: str      # Mã khoa (bắt buộc)


class DepartmentUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None


class DepartmentResponse(BaseModel):
    id: int
    name: str
    code: str

    class Config:
        from_attributes = True
```

---

### 5.10. `services/database.py` — Cấu hình kết nối Database

```python
from sqlalchemy import create_engine
# create_engine: tạo "engine" - đối tượng quản lý kết nối đến database

from sqlalchemy.orm import sessionmaker
# sessionmaker: factory tạo ra các Session để thao tác với database

from sqlalchemy_utils import create_database, database_exists
# Tiện ích: kiểm tra database đã tồn tại chưa và tự tạo nếu chưa có

from models.base import Base
# Import Base để truy cập metadata (danh sách các bảng)

DATABASE_URL = "mysql+pymysql://root:23062007@localhost/test"
# Chuỗi kết nối database theo format:
# "dialect+driver://username:password@host/database_name"
# - mysql+pymysql: sử dụng MySQL với driver PyMySQL
# - root: tên user MySQL
# - 23062007: mật khẩu
# - localhost: máy chủ MySQL chạy trên máy local
# - test: tên database

engine = create_engine(DATABASE_URL)
# Tạo engine - đối tượng trung tâm quản lý connection pool đến database
# Engine KHÔNG tạo kết nối ngay, mà tạo khi cần (lazy connection)

LocalSession = sessionmaker(
    bind=engine,         # Gắn engine vào session
    autoflush=False,     # Tắt auto flush (không tự đẩy thay đổi xuống DB)
    autocommit=False,    # Tắt auto commit (phải gọi commit() thủ công)
)
# sessionmaker tạo ra một "factory" (nhà máy) sản xuất Session
# Mỗi Session đại diện cho một "cuộc hội thoại" với database


def get_db():
    """Generator function cung cấp database session cho mỗi request."""
    db = LocalSession()          # Tạo session mới
    try:
        with db.begin():         # Bắt đầu transaction
            yield db             # "Nhả" session cho hàm gọi sử dụng
            # Nếu không có lỗi, transaction sẽ tự commit khi thoát with
    finally:
        db.close()               # Luôn đóng session sau khi dùng xong
# Đây là dependency injection pattern:
# - Mỗi API request sẽ nhận một session riêng
# - Transaction tự commit nếu thành công, tự rollback nếu có exception
# - Session luôn được đóng dù có lỗi hay không (finally)


def create_tables():
    """Tạo tất cả bảng trong database nếu chưa tồn tại."""
    Base.metadata.create_all(bind=engine)
    # Base.metadata chứa thông tin tất cả bảng đã khai báo
    # create_all() sẽ tạo bảng nào chưa có, bỏ qua bảng đã tồn tại


if not database_exists(DATABASE_URL):
    create_database(DATABASE_URL)
# Kiểm tra database "test" đã tồn tại chưa
# Nếu chưa → tự động tạo database mới
# Chạy khi module được import lần đầu
```

**Khái niệm Session & Transaction:**
- **Session**: Đại diện cho một "phiên làm việc" với database, giữ các thay đổi trong bộ nhớ cho đến khi commit.
- **Transaction**: Một nhóm thao tác database đảm bảo tính toàn vẹn — hoặc tất cả thành công (commit), hoặc tất cả bị hủy (rollback).

---

### 5.11. `services/student.py` — Service Sinh viên (Business Logic)

```python
from sqlalchemy.orm import Session
# Import kiểu Session để type hint

from fastapi import HTTPException, status
# - HTTPException: ngoại lệ HTTP, tự động trả về response lỗi cho client
# - status: module chứa các mã HTTP status code

from models.student import Student
# Import model Student

from schemas.student import StudentCreate, StudentUpdate
# Import schema để type hint cho dữ liệu đầu vào


def create_student(db: Session, student_data: StudentCreate):
    """Tạo sinh viên mới trong database."""
    try:
        student = Student(**student_data.model_dump())
        # student_data.model_dump() → chuyển Pydantic object thành dict
        # Ví dụ: {"full_name": "Nguyen Van A", "status": "active", "department_id": 1}
        # **dict → unpack dict thành keyword arguments
        # Tương đương: Student(full_name="Nguyen Van A", status="active", department_id=1)

        db.add(student)
        # Thêm đối tượng student vào session (chưa lưu vào DB, chỉ đánh dấu "pending")

        db.flush()
        # Đẩy các thay đổi pending xuống database (thực thi SQL INSERT)
        # Nhưng CHƯA commit transaction (vẫn có thể rollback)
        # Sau flush, student.id sẽ có giá trị do database tự tạo

        db.refresh(student)
        # Tải lại dữ liệu mới nhất của student từ database vào object
        # Đảm bảo object có đầy đủ dữ liệu (bao gồm giá trị default, id,...)

        return student

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )
        # Nếu có lỗi (ví dụ: trùng dữ liệu), trả về HTTP 500 với thông tin lỗi


def get_student(db: Session, student_id: int):
    """Lấy thông tin 1 sinh viên theo id."""
    student = db.query(Student).filter(Student.id == student_id).first()
    # db.query(Student): tạo câu SELECT trên bảng students
    # .filter(Student.id == student_id): thêm điều kiện WHERE id = student_id
    # .first(): lấy kết quả đầu tiên, trả về None nếu không tìm thấy

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with id {student_id} not found",
        )
        # Nếu không tìm thấy → trả HTTP 404 Not Found

    return student


def get_students(db: Session, skip: int = 0, limit: int = 100):
    """Lấy danh sách sinh viên có phân trang."""
    return db.query(Student).offset(skip).limit(limit).all()
    # .offset(skip): bỏ qua skip bản ghi đầu tiên (phân trang)
    # .limit(limit): giới hạn số bản ghi trả về
    # .all(): trả về danh sách tất cả kết quả
    # Ví dụ: skip=10, limit=5 → lấy bản ghi từ thứ 11 đến 15


def update_student(db: Session, student_id: int, student_data: StudentUpdate):
    """Cập nhật thông tin sinh viên."""
    student = get_student(db, student_id)
    # Tìm sinh viên, nếu không tồn tại sẽ raise 404

    update_data = student_data.model_dump(exclude_unset=True)
    # model_dump(exclude_unset=True): chỉ lấy các trường mà client ĐÃ GỬI
    # Ví dụ: client gửi {"full_name": "New Name"} → chỉ trả về {"full_name": "New Name"}
    # Các trường không gửi (status, department_id) sẽ bị loại bỏ

    for key, value in update_data.items():
        setattr(student, key, value)
    # Duyệt qua từng trường cần cập nhật
    # setattr(student, "full_name", "New Name") tương đương student.full_name = "New Name"

    db.flush()       # Đẩy thay đổi xuống database
    db.refresh(student)  # Tải lại dữ liệu mới nhất
    return student


def delete_student(db: Session, student_id: int):
    """Xóa sinh viên khỏi database."""
    student = get_student(db, student_id)
    # Tìm sinh viên, nếu không tồn tại sẽ raise 404

    db.delete(student)
    # Đánh dấu xóa đối tượng trong session

    db.flush()
    # Thực thi SQL DELETE

    return student
    # Trả về thông tin sinh viên vừa xóa (để client biết đã xóa đúng)
```

**Tại sao dùng `flush()` thay vì `commit()`?**
Vì transaction được quản lý bởi `db.begin()` trong `get_db()`. Service chỉ cần `flush()` để đẩy SQL xuống database, còn `commit()` sẽ tự động xảy ra khi request hoàn tất thành công. Nếu có lỗi, toàn bộ transaction sẽ rollback.

---

### 5.12. `services/course.py` — Service Môn học

Cấu trúc **tương tự `services/student.py`** với 5 hàm CRUD:

```python
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from models.course import Course
from schemas.course import CourseCreate, CourseUpdate


def create_course(db: Session, course_data: CourseCreate):
    # Tạo môn học mới (logic giống create_student)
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
    # Lấy 1 môn học theo id
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Course with id {course_id} not found",
        )
    return course


def get_courses(db: Session, skip: int = 0, limit: int = 100):
    # Lấy danh sách môn học có phân trang
    return db.query(Course).offset(skip).limit(limit).all()


def update_course(db: Session, course_id: int, course_data: CourseUpdate):
    # Cập nhật môn học
    course = get_course(db, course_id)
    update_data = course_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(course, key, value)
    db.flush()
    db.refresh(course)
    return course


def delete_course(db: Session, course_id: int):
    # Xóa môn học
    course = get_course(db, course_id)
    db.delete(course)
    db.flush()
    return course
```

---

### 5.13. `services/department.py` — Service Khoa

Cấu trúc **tương tự** với 5 hàm CRUD cho Department:

```python
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from models.department import Department
from schemas.department import DepartmentCreate, DepartmentUpdate


def create_department(db: Session, department_data: DepartmentCreate):
    # Tạo khoa mới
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
    # Lấy 1 khoa theo id
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Department with id {department_id} not found",
        )
    return department


def get_departments(db: Session, skip: int = 0, limit: int = 100):
    # Lấy danh sách khoa có phân trang
    return db.query(Department).offset(skip).limit(limit).all()


def update_department(db: Session, department_id: int, department_data: DepartmentUpdate):
    # Cập nhật khoa
    department = get_department(db, department_id)
    update_data = department_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(department, key, value)
    db.flush()
    db.refresh(department)
    return department


def delete_department(db: Session, department_id: int):
    # Xóa khoa
    department = get_department(db, department_id)
    db.delete(department)
    db.flush()
    return department
```

---

### 5.14. `routers/student.py` — API Endpoints Sinh viên

```python
from typing import List
# List dùng để khai báo kiểu trả về là danh sách

from fastapi import APIRouter, Depends
# - APIRouter: tạo nhóm route (thay vì gắn trực tiếp vào app)
# - Depends: cơ chế Dependency Injection của FastAPI

from sqlalchemy.orm import Session
from services.database import get_db
# Import hàm get_db để inject database session

from schemas.student import StudentCreate, StudentUpdate, StudentResponse
# Import các schema cho dữ liệu đầu vào/đầu ra

from services.student import (
    create_student,
    get_student,
    get_students,
    update_student,
    delete_student,
)
# Import các hàm nghiệp vụ từ service

router = APIRouter(prefix="/students", tags=["Students"])
# Tạo router với:
# - prefix="/students": tất cả route bắt đầu bằng /students
# - tags=["Students"]: nhóm các endpoint trong Swagger UI docs


@router.post("/", response_model=StudentResponse, status_code=201)
def create(student_data: StudentCreate, db: Session = Depends(get_db)):
    return create_student(db, student_data)
# POST /students/
# - student_data: FastAPI tự parse request body JSON thành StudentCreate
# - db: Session database được inject qua Depends(get_db)
# - response_model=StudentResponse: tự động serialize kết quả theo schema
# - status_code=201: trả HTTP 201 Created khi thành công


@router.get("/", response_model=List[StudentResponse])
def read_all(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_students(db, skip=skip, limit=limit)
# GET /students/?skip=0&limit=100
# - skip, limit: query parameters cho phân trang
# - response_model=List[StudentResponse]: trả về danh sách


@router.get("/{student_id}", response_model=StudentResponse)
def read_one(student_id: int, db: Session = Depends(get_db)):
    return get_student(db, student_id)
# GET /students/1
# - student_id: path parameter, FastAPI tự parse từ URL


@router.put("/{student_id}", response_model=StudentResponse)
def update(student_id: int, student_data: StudentUpdate, db: Session = Depends(get_db)):
    return update_student(db, student_id, student_data)
# PUT /students/1
# - student_id: path parameter
# - student_data: request body JSON


@router.delete("/{student_id}", response_model=StudentResponse)
def delete(student_id: int, db: Session = Depends(get_db)):
    return delete_student(db, student_id)
# DELETE /students/1
```

---

### 5.15. `routers/course.py` — API Endpoints Môn học

Cấu trúc **tương tự `routers/student.py`**:

```python
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from services.database import get_db
from schemas.course import CourseCreate, CourseUpdate, CourseResponse
from services.course import (
    create_course, get_course, get_courses, update_course, delete_course,
)

router = APIRouter(prefix="/courses", tags=["Courses"])
# Prefix: /courses

# POST /courses/        → Tạo môn học mới
# GET  /courses/        → Lấy danh sách môn học
# GET  /courses/{id}    → Lấy 1 môn học
# PUT  /courses/{id}    → Cập nhật môn học
# DELETE /courses/{id}  → Xóa môn học
```

---

### 5.16. `routers/department.py` — API Endpoints Khoa

Cấu trúc **tương tự**:

```python
router = APIRouter(prefix="/departments", tags=["Departments"])
# Prefix: /departments

# POST /departments/        → Tạo khoa mới
# GET  /departments/        → Lấy danh sách khoa
# GET  /departments/{id}    → Lấy 1 khoa
# PUT  /departments/{id}    → Cập nhật khoa
# DELETE /departments/{id}  → Xóa khoa
```

---

### 5.17. `services/main.py` — Điểm khởi chạy ứng dụng

```python
from contextlib import asynccontextmanager
# asynccontextmanager: decorator tạo async context manager
# Dùng cho lifespan event của FastAPI (startup/shutdown)

from fastapi import FastAPI
# FastAPI: class chính để tạo ứng dụng

from fastapi.middleware.cors import CORSMiddleware
# Middleware xử lý CORS

import models  # noqa: F401
# Import package models để tất cả model được đăng ký vào Base.metadata
# noqa: F401 → bỏ qua cảnh báo linter "imported but unused"
# QUAN TRỌNG: nếu không import, các bảng sẽ không được tạo!

from services.database import create_tables
from routers.student import router as student_router
from routers.department import router as department_router
from routers.course import router as course_router
# Import hàm tạo bảng và các router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Lifespan event: chạy code khi app khởi động và tắt
    # --- STARTUP ---
    create_tables()         # Tạo tất cả bảng trong database
    yield                   # Ứng dụng đang chạy, xử lý request
    # --- SHUTDOWN ---
    # Có thể thêm cleanup code ở đây (đóng connection, dọn cache,...)


app = FastAPI(
    title="Student Management API",                # Tên hiển thị trên Swagger
    description="API quản lý sinh viên, khoa và môn học",  # Mô tả
    version="1.0.0",                               # Phiên bản
    lifespan=lifespan,                             # Gắn lifespan event
)


# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Cho phép mọi origin (domain)
    allow_credentials=True,       # Cho phép gửi cookie
    allow_methods=["*"],          # Cho phép mọi HTTP method (GET, POST,...)
    allow_headers=["*"],          # Cho phép mọi header
)
# Middleware là lớp xử lý "ở giữa" (middle) request và response
# CORS middleware thêm các header cần thiết để trình duyệt cho phép cross-origin request


# Include routers
app.include_router(student_router)       # Gắn /students/* endpoints
app.include_router(department_router)    # Gắn /departments/* endpoints
app.include_router(course_router)        # Gắn /courses/* endpoints
# include_router gắn các route đã định nghĩa trong router vào ứng dụng chính


@app.get("/")
def root():
    return {"message": "Student Management API is running"}
# Endpoint gốc: GET /
# Trả về JSON đơn giản để kiểm tra API đang hoạt động
```

---

## 6. Sơ đồ quan hệ giữa các bảng

```
┌──────────────┐       1:N        ┌──────────────┐       N:N        ┌──────────────┐
│ departments  │◄─────────────────│   students   │────────────────►│   courses    │
├──────────────┤                  ├──────────────┤                  ├──────────────┤
│ id (PK)      │                  │ id (PK)      │                  │ id (PK)      │
│ name         │                  │ full_name    │                  │ name         │
│ code (UQ)    │                  │ status       │                  │ code (UQ)    │
└──────────────┘                  │ department_id│                  │ credits      │
                                  │   (FK)       │                  └──────────────┘
                                  └──────────────┘
                                         │                                │
                                         │            N:N                 │
                                         └──────────┐   ┌────────────────┘
                                                    ▼   ▼
                                              ┌──────────────┐
                                              │student_course│
                                              ├──────────────┤
                                              │ student_id   │
                                              │   (PK, FK)   │
                                              │ course_id    │
                                              │   (PK, FK)   │
                                              └──────────────┘
```

- **PK** = Primary Key (Khóa chính)
- **FK** = Foreign Key (Khóa ngoại)
- **UQ** = Unique (Duy nhất)

---

## 7. Luồng hoạt động của API

Khi client gửi request `POST /students/` với body `{"full_name": "Nguyen Van A"}`:

```
Client (Trình duyệt / Postman)
    │
    ▼
[1] FastAPI nhận HTTP Request
    │
    ▼
[2] CORS Middleware kiểm tra origin
    │
    ▼
[3] Router (routers/student.py)
    │   - Parse path: POST /students/
    │   - Parse body JSON → StudentCreate schema (Pydantic validation)
    │   - Inject db Session qua Depends(get_db)
    │
    ▼
[4] Service (services/student.py)
    │   - create_student(db, student_data)
    │   - Tạo Student ORM object
    │   - db.add() → db.flush() → db.refresh()
    │
    ▼
[5] SQLAlchemy ORM
    │   - Chuyển đổi thao tác Python → SQL:
    │     INSERT INTO students (full_name, status) VALUES ('Nguyen Van A', 'active')
    │
    ▼
[6] MySQL Database
    │   - Thực thi SQL, lưu dữ liệu
    │   - Trả về id được tạo
    │
    ▼
[7] Response ngược lại
    │   - ORM object → Pydantic StudentResponse → JSON
    │   - HTTP 201 Created
    │
    ▼
Client nhận response: {"id": 1, "full_name": "Nguyen Van A", "status": "active", ...}
```

---

## Tóm tắt các lý thuyết chính

| Lý thuyết | Áp dụng trong project |
|-----------|----------------------|
| **REST API** | Thiết kế endpoint theo chuẩn HTTP (GET, POST, PUT, DELETE) |
| **ORM** | SQLAlchemy ánh xạ class Python ↔ bảng database |
| **MVC / 3-Layer** | Tách code thành Model, Service, Router |
| **Dependency Injection** | FastAPI `Depends()` inject database session |
| **Data Validation** | Pydantic schema kiểm tra dữ liệu đầu vào/đầu ra |
| **Database Relationships** | One-to-Many (Khoa→SV), Many-to-Many (SV↔Môn học) |
| **Transaction Management** | Session + begin() đảm bảo ACID |
| **CORS** | Middleware cho phép cross-origin request |
| **Enum** | Giới hạn giá trị hợp lệ cho trạng thái sinh viên |
| **Composite Primary Key** | Khóa chính kép trong bảng trung gian |

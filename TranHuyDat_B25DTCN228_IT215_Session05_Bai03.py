"""
1. Phân tích bài toán
- Input:
  + Request Body (JSON) chứa 2 trường: student_id (int), course_id (int).
- Output khi thành công:
  + HTTP Status Code: 201 (Created).
  + Chuỗi JSON chứa thông tin phiếu đăng ký mới được tạo.
- Output khi thất bại:
  + Lỗi 404 (Not Found): Nếu student_id hoặc course_id không tồn tại.
  + Lỗi 400 (Bad Request): Báo lỗi cụ thể nếu bị trùng ("Student already registered this course") hoặc lớp đã đầy ("Course is full").
2. Đề xuất giải pháp & Hướng xử lý
- Bước 1: Khai báo Pydantic Model để nhận dữ liệu đầu vào.
- Bước 2: Bẫy dữ liệu cơ bản - Duyệt list students và courses để đảm bảo ID truyền lên là có thật (tồn tại).
- Bước 3: Xử lý Bẫy 1 (Trùng lặp) - Duyệt list registrations, nếu có bản ghi nào trùng cả student_id và course_id -> raise HTTP 400.
- Bước 4: Xử lý Bẫy 2 (Sĩ số) - Đếm số lượng phiếu đăng ký hiện tại của course_id. Lấy số đó so sánh với 'capacity' của khóa học. Nếu >= capacity -> raise HTTP 400.
- Bước 5: Nếu pass qua toàn bộ bẫy, tạo ID mới cho registration, lưu vào mảng và trả về Status 201.
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

students = [
    {"id": 1, "name": "Nguyen Van A"},
    {"id": 2, "name": "Tran Thi B"},
    {"id": 3, "name": "Le Van C"},
]

courses = [
    {"id": 1, "name": "FastAPI Basic", "capacity": 2},
    {"id": 2, "name": "Python OOP", "capacity": 2},
]

registrations = [
    {"id": 1, "student_id": 1, "course_id": 1},
    {"id": 2, "student_id": 2, "course_id": 1},
]


class RegistrationCreate(BaseModel):
    student_id: int
    course_id: int


@app.post("/registrations", status_code=status.HTTP_201_CREATED)
def create_registration(reg: RegistrationCreate):
    student_exists = any(s.get("id") == reg.student_id for s in students)

    if not student_exists:
        raise HTTPException(status_code=404, detail="Student not found")

    target_course = next((c for c in courses if c.get("id") == reg.course_id), None)
    if not target_course:
        raise HTTPException(status_code=404, detail="Course not found")

    is_duplicate = any(
        r.get("student_id") == reg.student_id and r.get("course_id") == reg.course_id
        for r in registrations
    )
    if is_duplicate:
        raise HTTPException(
            status_code=400, detail="Student already registered this course"
        )

    current_enrollment = sum(
        1 for r in registrations if r.get("course_id") == reg.course_id
    )

    if current_enrollment >= target_course.get("capacity"):
        raise HTTPException(status_code=400, detail="Course is full")

    new_id = 1 if not registrations else max(r.get("id", 0) for r in registrations) + 1

    new_registration = {"id": new_id, **reg.model_dump()}

    registrations.append(new_registration)

    return {"message": "Đăng ký khóa học thành công", "data": new_registration}

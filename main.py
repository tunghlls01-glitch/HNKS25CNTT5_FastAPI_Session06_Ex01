from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional
app = FastAPI()
courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]
class Course(BaseModel):
    code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    duration: int = Field(..., ge=0)
    fee: float = Field(..., gt=0)
@app.post("/courses", status_code=status.HTTP_201_CREATED)
def create_courses(course: Course):
    for value in courses:
        if value["code"].upper() == course.code.upper():
            raise HTTPException(
                status_code=400,
                detail="Mã khóa học đã tồn tại"
            )
    new_course = {
        "id": len(courses) + 1,
        **course.model_dump()
    }
    courses.append(new_course)
    return {
        'message': 'Thêm khóa học thành công',
        'data': new_course
    }
@app.get("/courses/{course_id}")
def get_courses_id(course_id: int):
    lst = list(filter(lambda value: value["id"] == course_id, courses))
    if not lst:
        raise HTTPException(
            status_code=404,
            detail="Không có id này tồn tại trong mảng"
        )
    return {
        "message": "Lấy chi tiết khóa học theo id",
        "data": lst
    }
@app.put("/courses/{course_id}")
def update_courses(course_id: int, course: Course):
    for value in courses:
        if value["id"] != course_id and value["code"].upper() == course.code.upper():
            raise HTTPException(
                status_code=400,
                detail="Mã khóa học đã tồn tại"
            )
    for value in courses:
        if value["id"] == course_id:
            value.update(course.model_dump())
            return {
                "message": "cập nhật thành công",
            }
    raise HTTPException (
        status_code=404,
        detail="Không có id này tồn tại trong mảng"
    )
@app.delete("/courses/{course_id}")
def delete_courses(course_id: int):
    for value in courses:
        if value["id"] == course_id:
            courses.remove(value)
            return {
                "message": "xóa thành công",
            }
    raise HTTPException (
        status_code=404,
        detail="Không có id này tồn tại trong mảng"
    )

@app.get("/courses")
def search_courses(keyword: Optional[str] = None, min_fee: Optional[float] = None, max_fee: Optional[float] = None):
    lst = courses
    if keyword:
        lst = list(filter(lambda value:keyword.lower() in value["name"].lower() or keyword.lower() in value["code"].lower(), lst))
    if min_fee is not None:
        lst = list(filter(lambda value: value["fee"] >= min_fee,lst))
    if max_fee is not None:
        lst = list(filter(lambda value: value["fee"] <= max_fee,lst))
    return lst
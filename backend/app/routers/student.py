from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.middleware.auth import require_student, get_current_user
from app.models.user import User
from app.schemas.task import StudentTaskOut
from app.schemas.checkin import CheckinCreate, CheckinCreateResponse, StudentCheckinOut
from app.schemas.common import PaginatedResponse
from app.services.student_service import StudentService

router = APIRouter(tags=["学生端"])


@router.get("/tasks", response_model=list[StudentTaskOut])
def list_tasks(
    user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    return StudentService(db).list_tasks(user)


@router.get("/tasks/{task_id}", response_model=StudentTaskOut)
def get_task(
    task_id: int,
    user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    return StudentService(db).get_task(task_id, user)


@router.post("/checkins", response_model=CheckinCreateResponse, status_code=201)
def create_checkin(
    body: CheckinCreate,
    user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    result = StudentService(db).create_checkin(body.task_id, body.content, user)
    return CheckinCreateResponse(**result)


@router.get("/checkins", response_model=PaginatedResponse[StudentCheckinOut])
def history(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.role != "student":
        # 为了前端 checkinApi.list 兼容，允许任何已登录用户查看自己的打卡
        # 但 checkins 表只存学生的记录
        return PaginatedResponse(total=0, page=page, page_size=page_size, items=[])
    return StudentService(db).history(user, page, page_size)

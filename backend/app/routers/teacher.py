from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.middleware.auth import require_teacher
from app.models.user import User
from app.schemas.task import TaskOut, TaskCreate
from app.schemas.checkin import (
    TeacherCheckinResponse,
    ReviewAction,
)
from app.schemas.common import MessageResponse
from app.services.teacher_service import TeacherService

router = APIRouter(prefix="/teacher", tags=["教师端"])


@router.get("/tasks", response_model=list[TaskOut])
def list_tasks(
    user: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    return TeacherService(db).list_tasks(user)


@router.post("/tasks", response_model=TaskOut, status_code=201)
def create_task(
    body: TaskCreate,
    user: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    return TeacherService(db).create_task(body, user)


@router.get("/checkins", response_model=TeacherCheckinResponse)
def list_checkins(
    task_id: int = Query(...),
    status: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    return TeacherService(db).list_checkins(
        task_id=task_id,
        user=user,
        status=status,
        page=page,
        page_size=page_size,
    )


@router.post("/review/{checkin_id}", response_model=MessageResponse)
def review(
    checkin_id: int,
    body: ReviewAction,
    user: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    if body.action not in ("approved", "rejected"):
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail="action 只能为 approved 或 rejected")
    result = TeacherService(db).review(checkin_id, body.action, body.comment, user)
    return MessageResponse(**result)

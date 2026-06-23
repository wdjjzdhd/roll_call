from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.middleware.auth import require_admin, require_super_admin
from app.models.user import User
from app.schemas.auth import UserOut
from app.schemas.admin import (
    DashboardStats,
    UserCreate,
    UserUpdate,
    UserStatusUpdate,
    PasswordReset,
    AdminCreate,
)
from app.schemas.checkin import AdminCheckinOut
from app.schemas.common import PaginatedResponse, MessageResponse
from app.services.admin_service import AdminService

router = APIRouter(prefix="/admin", tags=["管理员端"])


@router.get("/dashboard", response_model=DashboardStats)
def dashboard(
    user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService(db).dashboard()


# --- 用户管理 ---


@router.get("/users", response_model=PaginatedResponse[UserOut])
def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str | None = Query(None),
    role: str | None = Query(None),
    is_active: bool | None = Query(None),
    user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService(db).list_users(page, page_size, keyword, role, is_active)


@router.post("/users", response_model=UserOut, status_code=201)
def create_user(
    body: UserCreate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService(db).create_user(body, current_user)


@router.patch("/users/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    body: UserUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService(db).update_user(user_id, body)


@router.post("/users/{user_id}/status", response_model=UserOut)
def set_user_status(
    user_id: int,
    body: UserStatusUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService(db).set_user_status(user_id, body.is_active, current_user)


@router.post("/users/{user_id}/reset-password", response_model=MessageResponse)
def reset_password(
    user_id: int,
    body: PasswordReset,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    result = AdminService(db).reset_password(user_id, body.password, current_user)
    return MessageResponse(**result)


# --- 管理员管理 ---


@router.get("/admins", response_model=PaginatedResponse[UserOut])
def list_admins(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str | None = Query(None),
    user: User = Depends(require_super_admin),
    db: Session = Depends(get_db),
):
    return AdminService(db).list_admins(page, page_size, keyword)


@router.post("/admins", response_model=UserOut, status_code=201)
def create_admin(
    body: AdminCreate,
    current_user: User = Depends(require_super_admin),
    db: Session = Depends(get_db),
):
    return AdminService(db).create_admin(body, current_user)


# --- 全量打卡记录 ---


@router.get("/checkins", response_model=PaginatedResponse[AdminCheckinOut])
def list_checkins_admin(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str | None = Query(None),
    class_name: str | None = Query(None),
    date: str | None = Query(None),
    checkin_type: str | None = Query(None),
    status: str | None = Query(None),
    user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService(db).list_checkins_admin(
        page=page,
        page_size=page_size,
        keyword=keyword,
        class_name=class_name,
        date_str=date,
        checkin_type=checkin_type,
        status=status,
    )

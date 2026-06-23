import logging

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.class_ import Class
from app.models.class_member import ClassMember
from app.repositories.user_repo import UserRepo
from app.repositories.class_repo import ClassRepo
from app.repositories.checkin_repo import CheckinRepo
from app.schemas.auth import UserOut
from app.schemas.admin import (
    DashboardStats,
    DashboardDayItem,
    UserCreate,
    UserUpdate,
)
from app.schemas.checkin import AdminCheckinOut
from app.schemas.common import PaginatedResponse
from app.services.auth_service import hash_password, _user_to_out
from app.time_utils import china_day_utc_bounds, china_today

logger = logging.getLogger("app.services.admin")


class AdminService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepo(db)
        self.class_repo = ClassRepo(db)
        self.checkin_repo = CheckinRepo(db)

    def dashboard(self) -> DashboardStats:
        active_students = self.user_repo.count_active_by_role("student")
        active_teachers = self.user_repo.count_active_by_role("teacher")

        # 以北京时间自然日统计，查询边界转换为 UTC 存储时间。
        today_start, today_end = china_day_utc_bounds(china_today())
        today_checkins = self.checkin_repo.count_today_checkins(today_start, today_end)

        pending_reviews = self.checkin_repo.count_pending_reviews()

        # 今日打卡率：基于今日提交的打卡去重学生数
        today_rate = "0%"
        if active_students > 0:
            from sqlalchemy import func
            from app.models.checkin import Checkin

            today_students = (
                self.db.query(func.count(func.distinct(Checkin.user_id)))
                .filter(
                    Checkin.submitted_at >= today_start,
                    Checkin.submitted_at < today_end,
                )
                .scalar()
                or 0
            )
            today_rate = f"{round(today_students / active_students * 100)}%"

        recent_days = [
            DashboardDayItem(date=item[0], count=item[1])
            for item in self.checkin_repo.get_recent_days_checkins(7)
        ]

        return DashboardStats(
            active_students=active_students,
            active_teachers=active_teachers,
            today_checkins=today_checkins,
            pending_reviews=pending_reviews,
            today_rate=today_rate,
            recent_days=recent_days,
        )

    def list_users(
        self,
        page: int = 1,
        page_size: int = 20,
        keyword: str | None = None,
        role: str | None = None,
        is_active: bool | None = None,
    ) -> PaginatedResponse[UserOut]:
        items, total = self.user_repo.list_users(
            roles=["student", "teacher"],
            keyword=keyword,
            role_filter=role if role else None,
            is_active=is_active,
            page=page,
            page_size=page_size,
        )

        return PaginatedResponse(
            total=total,
            page=page,
            page_size=page_size,
            items=[_user_to_out(u, self.db) for u in items],
        )

    def create_user(self, data: UserCreate, created_by: User) -> UserOut:
        existing = self.user_repo.get_by_username(data.username)
        if existing:
            raise HTTPException(status_code=409, detail="用户名已被注册")

        cls = self.class_repo.get_by_name(data.class_name)
        if not cls:
            raise HTTPException(status_code=422, detail="班级不存在，请联系管理员")

        user = User(
            username=data.username,
            password_hash=hash_password(data.password),
            real_name=data.real_name,
            role=data.role,
            is_active=True,
            created_by=created_by.id,
        )
        self.user_repo.create(user)

        member = ClassMember(
            class_id=cls.id,
            user_id=user.id,
            member_role=data.role,
            is_active=True,
        )
        self.class_repo.add_member(member)

        self.db.commit()
        logger.info("管理员创建用户: admin=%s, new_user=%s", created_by.username, user.username)
        return _user_to_out(user, self.db)

    def update_user(self, user_id: int, data: UserUpdate) -> UserOut:
        user = self.user_repo.get_by_id(user_id)
        if not user or user.role not in ("student", "teacher"):
            raise HTTPException(status_code=404, detail="用户不存在")

        if data.real_name is not None:
            user.real_name = data.real_name
        if data.role is not None:
            # 更新角色
            user.role = data.role
            # 更新班级成员角色
            if data.role in ("student", "teacher"):
                member = self.class_repo.get_active_member(user.id)
                if member:
                    member.member_role = data.role
        if data.class_name is not None:
            cls = self.class_repo.get_by_name(data.class_name)
            if not cls:
                raise HTTPException(status_code=422, detail="班级不存在，请联系管理员")
            # 更新班级成员关系
            member = self.class_repo.get_active_member(user.id)
            if member:
                member.class_id = cls.id

        self.user_repo.update(user)
        self.db.commit()
        return _user_to_out(user, self.db)

    def set_user_status(self, user_id: int, is_active: bool, current_user: User) -> UserOut:
        user = self.user_repo.get_by_id(user_id)
        if not user or user.role == "super_admin":
            raise HTTPException(status_code=404, detail="账号不存在或受保护")
        if user.role == "admin" and current_user.role != "super_admin":
            raise HTTPException(status_code=403, detail="只有超级管理员可以管理普通管理员")

        user.is_active = is_active
        self.user_repo.update(user)
        self.db.commit()
        logger.info("管理员%s停用/启用用户: user=%s, active=%s", current_user.username, user.username, is_active)
        return _user_to_out(user, self.db)

    def reset_password(self, user_id: int, password: str, current_user: User) -> dict:
        user = self.user_repo.get_by_id(user_id)
        if not user or user.role == "super_admin":
            raise HTTPException(status_code=404, detail="账号不存在或受保护")
        if user.role == "admin" and current_user.role != "super_admin":
            raise HTTPException(status_code=403, detail="只有超级管理员可以重置管理员密码")

        user.password_hash = hash_password(password)
        self.user_repo.update(user)
        self.db.commit()
        logger.info("管理员%s重置了用户%s的密码", current_user.username, user.username)
        return {"message": "密码已重置"}

    def list_admins(
        self,
        page: int = 1,
        page_size: int = 20,
        keyword: str | None = None,
    ) -> PaginatedResponse[UserOut]:
        items, total = self.user_repo.list_users(
            roles=["admin"],
            keyword=keyword,
            page=page,
            page_size=page_size,
        )

        return PaginatedResponse(
            total=total,
            page=page,
            page_size=page_size,
            items=[
                UserOut(
                    id=u.id,
                    username=u.username,
                    real_name=u.real_name,
                    role=u.role,
                    class_name=None,
                    is_active=u.is_active,
                    created_at=u.created_at,
                )
                for u in items
            ],
        )

    def create_admin(self, data, created_by: User) -> UserOut:
        existing = self.user_repo.get_by_username(data.username)
        if existing:
            raise HTTPException(status_code=409, detail="用户名已存在")

        user = User(
            username=data.username,
            password_hash=hash_password(data.password),
            real_name=data.real_name,
            role="admin",
            is_active=True,
            created_by=created_by.id,
        )
        self.user_repo.create(user)
        self.db.commit()
        logger.info("超管创建管理员: super_admin=%s, new_admin=%s", created_by.username, user.username)
        return UserOut(
            id=user.id,
            username=user.username,
            real_name=user.real_name,
            role=user.role,
            class_name=None,
            is_active=user.is_active,
            created_at=user.created_at,
        )

    def list_checkins_admin(
        self,
        page: int = 1,
        page_size: int = 20,
        keyword: str | None = None,
        class_name: str | None = None,
        date_str: str | None = None,
        checkin_type: str | None = None,
        status: str | None = None,
    ) -> PaginatedResponse[AdminCheckinOut]:
        items, total = self.checkin_repo.list_all_for_admin(
            keyword=keyword,
            class_name=class_name,
            date_str=date_str,
            checkin_type=checkin_type,
            status=status,
            page=page,
            page_size=page_size,
        )

        from app.models.user import User as UserModel
        from app.models.class_ import Class as ClassModel
        from app.models.class_member import ClassMember
        from app.models.checkin_task import CheckinTask
        from app.models.checkin_review import CheckinReview

        checkin_outs = []
        for item in items:
            student = self.db.query(UserModel).filter(UserModel.id == item.user_id).first()
            task = (
                self.db.query(CheckinTask).filter(CheckinTask.id == item.task_id).first()
            )

            # 获取学生班级名
            student_class_name = ""
            if student:
                member = (
                    self.db.query(ClassMember)
                    .filter(
                        ClassMember.user_id == student.id,
                        ClassMember.is_active == True,
                    )
                    .first()
                )
                if member:
                    cls_obj = self.db.query(ClassModel).filter(ClassModel.id == member.class_id).first()
                    if cls_obj:
                        student_class_name = cls_obj.name

            # 获取审核人姓名
            reviewer_name = None
            if item.status in ("approved", "rejected"):
                review = (
                    self.db.query(CheckinReview)
                    .filter(CheckinReview.checkin_id == item.id)
                    .order_by(CheckinReview.created_at.desc())
                    .first()
                )
                if review:
                    reviewer = self.db.query(UserModel).filter(UserModel.id == review.reviewer_id).first()
                    if reviewer:
                        reviewer_name = reviewer.real_name

            review_comment = None
            if item.status in ("approved", "rejected"):
                review = (
                    self.db.query(CheckinReview)
                    .filter(CheckinReview.checkin_id == item.id)
                    .order_by(CheckinReview.created_at.desc())
                    .first()
                )
                if review:
                    review_comment = review.comment or None

            checkin_outs.append(
                AdminCheckinOut(
                    id=item.id,
                    task_id=item.task_id,
                    task_title=task.title if task else "",
                    user_id=item.user_id,
                    username=student.username if student else "",
                    real_name=student.real_name if student else "",
                    class_name=student_class_name,
                    checkin_type=task.checkin_type if task else "",
                    content=item.content,
                    status=item.status,
                    created_at=item.submitted_at,
                    review_comment=review_comment,
                    reviewer_name=reviewer_name,
                )
            )

        return PaginatedResponse(
            total=total,
            page=page,
            page_size=page_size,
            items=checkin_outs,
        )

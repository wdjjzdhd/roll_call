import logging
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.checkin import Checkin
from app.models.class_member import ClassMember
from app.repositories.class_repo import ClassRepo
from app.repositories.task_repo import TaskRepo
from app.repositories.checkin_repo import CheckinRepo
from app.schemas.task import StudentTaskOut, MyCheckinBrief
from app.schemas.checkin import StudentCheckinOut
from app.schemas.common import PaginatedResponse

logger = logging.getLogger("app.services.student")


class StudentService:
    def __init__(self, db: Session):
        self.db = db
        self.class_repo = ClassRepo(db)
        self.task_repo = TaskRepo(db)
        self.checkin_repo = CheckinRepo(db)

    def _get_student_class_id(self, user: User) -> int:
        """获取学生所在班级ID"""
        member = self.class_repo.get_active_member(user.id)
        if not member:
            raise HTTPException(status_code=403, detail="您尚未加入任何班级")
        return member.class_id

    def list_tasks(self, user: User) -> list[StudentTaskOut]:
        class_id = self._get_student_class_id(user)
        cls = self.class_repo.get_by_id(class_id)
        tasks = self.task_repo.list_by_class(class_id)

        result = []
        for task in tasks:
            checkin = self.checkin_repo.get_by_user_and_task(user.id, task.id)
            my_checkin = None
            if checkin:
                my_checkin = MyCheckinBrief(id=checkin.id, status=checkin.status)

            result.append(
                StudentTaskOut(
                    id=task.id,
                    teacher_id=task.creator_id,
                    class_name=cls.name if cls else "",
                    checkin_type=task.checkin_type,
                    title=task.title,
                    description=task.description,
                    start_at=task.start_at,
                    end_at=task.end_at,
                    is_required=task.is_required,
                    is_closed=task.status in ("closed", "cancelled"),
                    created_at=task.created_at,
                    my_checkin=my_checkin,
                )
            )
        return result

    def get_task(self, task_id: int, user: User) -> StudentTaskOut:
        class_id = self._get_student_class_id(user)
        cls = self.class_repo.get_by_id(class_id)
        task = self.task_repo.get_by_id(task_id)

        if not task or task.class_id != class_id:
            raise HTTPException(status_code=404, detail="任务不存在")

        checkin = self.checkin_repo.get_by_user_and_task(user.id, task.id)
        my_checkin = None
        if checkin:
            my_checkin = MyCheckinBrief(id=checkin.id, status=checkin.status)

        return StudentTaskOut(
            id=task.id,
            teacher_id=task.creator_id,
            class_name=cls.name if cls else "",
            checkin_type=task.checkin_type,
            title=task.title,
            description=task.description,
            start_at=task.start_at,
            end_at=task.end_at,
            is_required=task.is_required,
            is_closed=task.status in ("closed", "cancelled"),
            created_at=task.created_at,
            my_checkin=my_checkin,
        )

    def create_checkin(self, task_id: int, content: str, user: User) -> dict:
        class_id = self._get_student_class_id(user)
        task = self.task_repo.get_by_id(task_id)

        if not task or task.class_id != class_id:
            raise HTTPException(status_code=404, detail="任务不存在或不属于您的班级")

        if task.status != "published":
            raise HTTPException(status_code=422, detail="任务当前不可提交")

        now_utc = datetime.now(timezone.utc)
        # 移除时区信息以便与数据库中的 naive datetime 比较
        now = now_utc.replace(tzinfo=None)
        if now < task.start_at or now > task.end_at:
            raise HTTPException(status_code=422, detail="当前不在任务开放时间范围内")

        existing = self.checkin_repo.get_by_user_and_task(user.id, task_id)
        if existing:
            raise HTTPException(status_code=409, detail="该任务已经打卡，不能重复提交")

        checkin = Checkin(
            task_id=task_id,
            user_id=user.id,
            content=content.strip(),
            status="pending",
        )
        self.checkin_repo.create(checkin)
        self.db.commit()

        logger.info("学生打卡提交: user=%s, task=%s, checkin=%s", user.username, task.title, checkin.id)
        return {"message": "打卡成功", "id": checkin.id}

    def history(
        self, user: User, page: int = 1, page_size: int = 20
    ) -> PaginatedResponse[StudentCheckinOut]:
        items, total = self.checkin_repo.list_by_student(user.id, page, page_size)

        from app.models.checkin_task import CheckinTask
        from app.models.checkin_review import CheckinReview

        checkin_outs = []
        for item in items:
            task = self.task_repo.get_by_id(item.task_id)
            # 获取最新审核评语
            review_comment = None
            if item.status in ("approved", "rejected"):
                review = (
                    self.db.query(CheckinReview)
                    .filter(CheckinReview.checkin_id == item.id)
                    .order_by(CheckinReview.created_at.desc())
                    .first()
                )
                if review:
                    review_comment = review.comment

            checkin_outs.append(
                StudentCheckinOut(
                    id=item.id,
                    task_id=item.task_id,
                    task_title=task.title if task else "",
                    user_id=item.user_id,
                    checkin_type=task.checkin_type if task else "",
                    content=item.content,
                    status=item.status,
                    created_at=item.submitted_at,
                    review_comment=review_comment,
                )
            )

        return PaginatedResponse(
            total=total,
            page=page,
            page_size=page_size,
            items=checkin_outs,
        )

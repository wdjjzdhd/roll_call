import logging

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.checkin_task import CheckinTask
from app.models.checkin_review import CheckinReview
from app.repositories.class_repo import ClassRepo
from app.repositories.task_repo import TaskRepo
from app.repositories.checkin_repo import CheckinRepo
from app.repositories.review_repo import ReviewRepo
from app.schemas.task import TaskOut, TaskCreate
from app.schemas.checkin import (
    TeacherCheckinOut,
    TeacherStats,
    TeacherCheckinResponse,
)

logger = logging.getLogger("app.services.teacher")


class TeacherService:
    def __init__(self, db: Session):
        self.db = db
        self.class_repo = ClassRepo(db)
        self.task_repo = TaskRepo(db)
        self.checkin_repo = CheckinRepo(db)
        self.review_repo = ReviewRepo(db)

    def _get_teacher_class_id(self, user: User) -> int:
        """获取教师有效班级关系，MVP 默认第一个班级"""
        member = self.class_repo.get_active_member(user.id)
        if not member:
            raise HTTPException(status_code=403, detail="您尚未分配任教班级")
        return member.class_id

    def _task_to_out(self, task: CheckinTask) -> TaskOut:
        cls = self.class_repo.get_by_id(task.class_id)
        return TaskOut(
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
        )

    def list_tasks(self, user: User) -> list[TaskOut]:
        tasks = self.task_repo.list_by_teacher(user.id)
        return [self._task_to_out(t) for t in tasks]

    def create_task(self, data: TaskCreate, user: User) -> TaskOut:
        class_id = self._get_teacher_class_id(user)

        if not data.title.strip():
            raise HTTPException(status_code=422, detail="任务标题不能为空")

        if data.end_at <= data.start_at:
            raise HTTPException(status_code=422, detail="截止时间必须晚于开始时间")

        task = CheckinTask(
            class_id=class_id,
            creator_id=user.id,
            checkin_type=data.checkin_type,
            title=data.title.strip(),
            description=data.description.strip(),
            start_at=data.start_at,
            end_at=data.end_at,
            is_required=data.is_required,
            status="published",
        )
        self.task_repo.create(task)
        self.db.commit()

        logger.info(
            "教师发布任务: teacher=%s, title=%s, type=%s",
            user.username,
            task.title,
            task.checkin_type,
        )
        return self._task_to_out(task)

    def list_checkins(
        self,
        task_id: int,
        user: User,
        status: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> TeacherCheckinResponse:
        # 校验任务属于当前教师
        task = self.task_repo.get_by_teacher_and_id(task_id, user.id)
        if not task:
            raise HTTPException(status_code=404, detail="任务不存在")

        cls = self.class_repo.get_by_id(task.class_id)

        # 统计
        total_students = self.class_repo.count_active_students(task.class_id)
        checked_in = self.checkin_repo.count_distinct_students_by_task(task_id)
        rate = f"{round(checked_in / total_students * 100)}%" if total_students else "0%"

        stats = TeacherStats(
            total_students=total_students,
            checked_in=checked_in,
            rate=rate,
        )

        # 查询打卡记录
        from app.models.user import User as UserModel

        checkins, total = self.checkin_repo.list_by_task(
            task_id, status=status, page=page, page_size=page_size
        )

        items = []
        for c in checkins:
            student = self.db.query(UserModel).filter(UserModel.id == c.user_id).first()
            items.append(
                TeacherCheckinOut(
                    id=c.id,
                    task_id=c.task_id,
                    task_title=task.title,
                    user_id=c.user_id,
                    username=student.username if student else "",
                    real_name=student.real_name if student else "",
                    class_name=cls.name if cls else "",
                    checkin_type=task.checkin_type,
                    content=c.content,
                    status=c.status,
                    created_at=c.submitted_at,
                )
            )

        return TeacherCheckinResponse(
            stats=stats,
            total=total,
            page=page,
            page_size=page_size,
            items=items,
        )

    def review(
        self, checkin_id: int, action: str, comment: str, user: User
    ) -> dict:
        checkin = self.checkin_repo.get_by_id(checkin_id)
        if not checkin:
            raise HTTPException(status_code=404, detail="打卡记录不存在")

        if checkin.status != "pending":
            raise HTTPException(status_code=422, detail="该记录已审核，不能重复操作")

        # 校验记录所属任务由当前教师发布
        task = self.task_repo.get_by_id(checkin.task_id)
        if not task or task.creator_id != user.id:
            raise HTTPException(status_code=403, detail="只能审核自己发布的任务下的记录")

        # 事务中更新状态和插入审核流水
        checkin.status = action
        self.checkin_repo.update(checkin)

        review = CheckinReview(
            checkin_id=checkin.id,
            reviewer_id=user.id,
            action=action,
            comment=comment,
        )
        self.review_repo.create(review)
        self.db.commit()

        logger.info(
            "教师审核打卡: teacher=%s, checkin=%s, action=%s",
            user.username,
            checkin_id,
            action,
        )
        return {"message": "审核完成"}

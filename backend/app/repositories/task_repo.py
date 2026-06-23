from datetime import datetime

from sqlalchemy.orm import Session

from app.models.checkin_task import CheckinTask


class TaskRepo:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, task_id: int) -> CheckinTask | None:
        return self.db.query(CheckinTask).filter(CheckinTask.id == task_id).first()

    def create(self, task: CheckinTask) -> CheckinTask:
        self.db.add(task)
        self.db.flush()
        return task

    def list_by_class(
        self,
        class_id: int,
        include_cancelled: bool = False,
    ) -> list[CheckinTask]:
        q = self.db.query(CheckinTask).filter(CheckinTask.class_id == class_id)
        if not include_cancelled:
            q = q.filter(CheckinTask.status != "cancelled")
        return q.order_by(CheckinTask.end_at.asc()).all()

    def list_by_teacher(
        self,
        creator_id: int,
    ) -> list[CheckinTask]:
        return (
            self.db.query(CheckinTask)
            .filter(CheckinTask.creator_id == creator_id)
            .order_by(CheckinTask.created_at.desc())
            .all()
        )

    def get_by_teacher_and_id(
        self, task_id: int, creator_id: int
    ) -> CheckinTask | None:
        return (
            self.db.query(CheckinTask)
            .filter(CheckinTask.id == task_id, CheckinTask.creator_id == creator_id)
            .first()
        )

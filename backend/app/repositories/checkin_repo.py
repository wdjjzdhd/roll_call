from datetime import datetime, date

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.checkin import Checkin
from app.time_utils import china_day_utc_bounds, china_today


class CheckinRepo:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, checkin_id: int) -> Checkin | None:
        return self.db.query(Checkin).filter(Checkin.id == checkin_id).first()

    def get_by_user_and_task(self, user_id: int, task_id: int) -> Checkin | None:
        return (
            self.db.query(Checkin)
            .filter(Checkin.user_id == user_id, Checkin.task_id == task_id)
            .first()
        )

    def create(self, checkin: Checkin) -> Checkin:
        self.db.add(checkin)
        self.db.flush()
        return checkin

    def update(self, checkin: Checkin) -> Checkin:
        self.db.flush()
        return checkin

    def list_by_student(
        self, user_id: int, page: int = 1, page_size: int = 20
    ) -> tuple[list[Checkin], int]:
        q = self.db.query(Checkin).filter(Checkin.user_id == user_id)
        total = q.count()
        items = (
            q.order_by(Checkin.submitted_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total

    def list_by_task(
        self,
        task_id: int,
        status: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Checkin], int]:
        q = self.db.query(Checkin).filter(Checkin.task_id == task_id)
        if status:
            q = q.filter(Checkin.status == status)
        total = q.count()
        items = (
            q.order_by(Checkin.submitted_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total

    def count_distinct_students_by_task(self, task_id: int) -> int:
        return (
            self.db.query(func.count(func.distinct(Checkin.user_id)))
            .filter(Checkin.task_id == task_id)
            .scalar()
            or 0
        )

    def list_all_for_admin(
        self,
        keyword: str | None = None,
        class_name: str | None = None,
        date_str: str | None = None,
        checkin_type: str | None = None,
        status: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Checkin], int]:
        from app.models.user import User
        from app.models.class_ import Class
        from app.models.class_member import ClassMember
        from app.models.checkin_task import CheckinTask

        q = (
            self.db.query(Checkin)
            .join(User, Checkin.user_id == User.id)
            .join(CheckinTask, Checkin.task_id == CheckinTask.id)
        )

        if keyword:
            like = f"%{keyword}%"
            q = q.filter(
                (User.username.ilike(like))
                | (User.real_name.ilike(like))
                | (Checkin.content.ilike(like))
            )

        if class_name:
            like = f"%{class_name}%"
            q = q.join(
                ClassMember,
                (ClassMember.user_id == Checkin.user_id) & (ClassMember.is_active == True),
            ).join(Class, (Class.id == ClassMember.class_id))
            q = q.filter(Class.name.ilike(like))

        if checkin_type:
            q = q.filter(CheckinTask.checkin_type == checkin_type)

        if status:
            q = q.filter(Checkin.status == status)

        if date_str:
            try:
                target_date = date.fromisoformat(date_str)
                start_dt, end_dt = china_day_utc_bounds(target_date)
                q = q.filter(
                    Checkin.submitted_at >= start_dt,
                    Checkin.submitted_at < end_dt,
                )
            except ValueError:
                pass

        total = q.count()
        items = (
            q.order_by(Checkin.submitted_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total

    def count_today_checkins(self, today_start: datetime, today_end: datetime) -> int:
        return (
            self.db.query(Checkin)
            .filter(
                Checkin.submitted_at >= today_start,
                Checkin.submitted_at < today_end,
            )
            .count()
        )

    def count_pending_reviews(self) -> int:
        return (
            self.db.query(Checkin).filter(Checkin.status == "pending").count()
        )

    def get_recent_days_checkins(
        self, days: int = 7
    ) -> list[tuple[str, int]]:
        """返回最近 N 天每天的打卡数量"""
        from datetime import timedelta

        results = []
        for i in range(days - 1, -1, -1):
            d = china_today() - timedelta(days=i)
            day_start, day_end = china_day_utc_bounds(d)
            count = (
                self.db.query(Checkin)
                .filter(
                    Checkin.submitted_at >= day_start,
                    Checkin.submitted_at < day_end,
                )
                .count()
            )
            results.append((d.strftime("%m-%d"), count))
        return results

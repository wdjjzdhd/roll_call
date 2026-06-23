"""测试：学生端"""
from datetime import datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.class_ import Class
from app.models.class_member import ClassMember
from app.models.checkin_task import CheckinTask
from app.services.auth_service import hash_password
from app.middleware.auth import create_access_token


def _create_student_with_class(db: Session, username: str, class_code: str, class_name: str):
    """创建学生和班级的辅助函数"""
    cls = db.query(Class).filter(Class.code == class_code).first()
    if not cls:
        cls = Class(code=class_code, name=class_name, enrollment_year=2022)
        db.add(cls)
        db.flush()

    user = db.query(User).filter(User.username == username).first()
    if not user:
        user = User(
            username=username,
            password_hash=hash_password("123456"),
            real_name=username,
            role="student",
        )
        db.add(user)
        db.flush()

    member = (
        db.query(ClassMember)
        .filter(ClassMember.user_id == user.id, ClassMember.class_id == cls.id)
        .first()
    )
    if not member:
        member = ClassMember(
            class_id=cls.id,
            user_id=user.id,
            member_role="student",
        )
        db.add(member)
        db.flush()

    return user, cls


class TestStudentTasks:
    """测试：学生任务"""

    def test_student_only_sees_own_class_tasks(self, client: TestClient, db: Session):
        """学生只能看到本班任务"""
        # 创建两个班级和学生
        stu1, cls1 = _create_student_with_class(db, "stu_class1", "SC01", "一班")
        stu2, cls2 = _create_student_with_class(db, "stu_class2", "SC02", "二班")

        now = datetime.utcnow()
        # 一班的任务
        task1 = CheckinTask(
            class_id=cls1.id, creator_id=stu1.id,
            checkin_type="dorm", title="一班任务",
            start_at=now - timedelta(hours=1),
            end_at=now + timedelta(hours=5),
        )
        db.add(task1)
        # 二班的任务
        task2 = CheckinTask(
            class_id=cls2.id, creator_id=stu2.id,
            checkin_type="class", title="二班任务",
            start_at=now - timedelta(hours=1),
            end_at=now + timedelta(hours=5),
        )
        db.add(task2)
        db.commit()

        token = create_access_token(stu1.id)
        resp = client.get("/api/tasks", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        tasks = resp.json()
        assert len(tasks) == 1
        assert tasks[0]["title"] == "一班任务"


class TestCheckin:
    """测试：打卡提交"""

    def test_cannot_duplicate_checkin(self, client: TestClient, db: Session):
        """不能重复提交同一任务"""
        stu, cls = _create_student_with_class(db, "dup_checkin", "DC01", "重复打卡班")

        now = datetime.utcnow()
        task = CheckinTask(
            class_id=cls.id, creator_id=stu.id,
            checkin_type="dorm", title="防重复任务",
            start_at=now - timedelta(hours=2),
            end_at=now + timedelta(hours=5),
            status="published",
        )
        db.add(task)
        db.commit()

        token = create_access_token(stu.id)
        headers = {"Authorization": f"Bearer {token}"}

        # 第一次提交
        resp = client.post("/api/checkins", headers=headers, json={
            "task_id": task.id,
            "content": "这是第一次打卡提交，内容必须足够长才行啊",
        })
        assert resp.status_code == 201
        assert resp.json()["message"] == "打卡成功"
        assert isinstance(resp.json()["id"], int)

        # 第二次提交应被拒绝
        resp = client.post("/api/checkins", headers=headers, json={
            "task_id": task.id,
            "content": "这是第二次打卡提交，不应该被允许重复提交",
        })
        assert resp.status_code == 409

    def test_cannot_submit_outside_time_range(self, client: TestClient, db: Session):
        """不能在时段外提交"""
        stu, cls = _create_student_with_class(db, "time_range", "TR01", "时间范围班")

        now = datetime.utcnow()
        # 任务在未来才开始
        task = CheckinTask(
            class_id=cls.id, creator_id=stu.id,
            checkin_type="class", title="未来任务",
            start_at=now + timedelta(hours=10),
            end_at=now + timedelta(hours=20),
            status="published",
        )
        db.add(task)
        db.commit()

        token = create_access_token(stu.id)
        resp = client.post("/api/checkins", headers={"Authorization": f"Bearer {token}"}, json={
            "task_id": task.id,
            "content": "提前提交不应该被允许，内容需要足够长",
        })
        assert resp.status_code == 422

    def test_content_too_short_rejected(self, client: TestClient, db: Session):
        """内容太短被拒绝"""
        stu, cls = _create_student_with_class(db, "short_content", "SC01", "短内容班")

        now = datetime.utcnow()
        task = CheckinTask(
            class_id=cls.id, creator_id=stu.id,
            checkin_type="dorm", title="短内容测试",
            start_at=now - timedelta(hours=1),
            end_at=now + timedelta(hours=5),
            status="published",
        )
        db.add(task)
        db.commit()

        token = create_access_token(stu.id)
        resp = client.post("/api/checkins", headers={"Authorization": f"Bearer {token}"}, json={
            "task_id": task.id,
            "content": "太短",
        })
        assert resp.status_code == 422

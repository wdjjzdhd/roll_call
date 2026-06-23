"""测试：教师端"""
from datetime import datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.class_ import Class
from app.models.class_member import ClassMember
from app.models.checkin_task import CheckinTask
from app.models.checkin import Checkin
from app.services.auth_service import hash_password
from app.middleware.auth import create_access_token


def _create_teacher_with_class(db: Session, username: str):
    cls = db.query(Class).filter(Class.code == "TEACH01").first()
    if not cls:
        cls = Class(code="TEACH01", name="教师测试班", enrollment_year=2022)
        db.add(cls)
        db.flush()

    user = db.query(User).filter(User.username == username).first()
    if not user:
        user = User(
            username=username,
            password_hash=hash_password("123456"),
            real_name=username,
            role="teacher",
        )
        db.add(user)
        db.flush()

    member = (
        db.query(ClassMember)
        .filter(ClassMember.user_id == user.id, ClassMember.class_id == cls.id)
        .first()
    )
    if not member:
        member = ClassMember(class_id=cls.id, user_id=user.id, member_role="teacher")
        db.add(member)
        db.flush()

    return user, cls


def _create_student_in_class(db: Session, username: str, cls: Class):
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
        member = ClassMember(class_id=cls.id, user_id=user.id, member_role="student")
        db.add(member)
        db.flush()

    return user


class TestTeacherTasks:
    """测试：教师任务管理"""

    def test_teacher_can_create_task(self, client: TestClient, db: Session):
        """教师可以创建任务"""
        teacher, cls = _create_teacher_with_class(db, "teacher_create")
        db.commit()

        token = create_access_token(teacher.id)
        now = datetime.utcnow()
        resp = client.post("/api/teacher/tasks", headers={"Authorization": f"Bearer {token}"}, json={
            "checkin_type": "class",
            "title": "测试课堂任务",
            "description": "这是测试描述内容",
            "start_at": now.isoformat(),
            "end_at": (now + timedelta(hours=3)).isoformat(),
            "is_required": True,
        })
        assert resp.status_code == 201
        assert resp.json()["title"] == "测试课堂任务"
        assert resp.json()["checkin_type"] == "class"

    def test_teacher_cannot_review_others_task(self, client: TestClient, db: Session):
        """教师不能审核其他教师的打卡记录"""
        teacher1, cls1 = _create_teacher_with_class(db, "teacher_a")
        teacher2, cls2 = _create_teacher_with_class(db, "teacher_b")
        # 为 teacher2 创建不同班级
        cls2_alt = Class(code="TEACH02", name="教师测试班2", enrollment_year=2022)
        db.add(cls2_alt)
        db.flush()
        member2 = ClassMember(class_id=cls2_alt.id, user_id=teacher2.id, member_role="teacher")
        db.add(member2)
        # student 在 teacher2 的班级
        stu = _create_student_in_class(db, "review_student", cls2_alt)
        db.flush()

        now = datetime.utcnow()
        # teacher2 的任务
        task = CheckinTask(
            class_id=cls2_alt.id, creator_id=teacher2.id,
            checkin_type="dorm", title="别人的任务",
            start_at=now - timedelta(hours=1),
            end_at=now + timedelta(hours=5),
            status="published",
        )
        db.add(task)
        db.flush()

        checkin = Checkin(task_id=task.id, user_id=stu.id, content="学生提交的打卡内容，至少十个字以上")
        db.add(checkin)
        db.commit()

        # teacher1 尝试审核 teacher2 任务下的打卡
        token1 = create_access_token(teacher1.id)
        resp = client.post(f"/api/teacher/review/{checkin.id}", headers={"Authorization": f"Bearer {token1}"}, json={
            "action": "approved",
            "comment": "越权审核",
        })
        assert resp.status_code == 403

    def test_review_only_pending_records(self, client: TestClient, db: Session):
        """只能审核 pending 状态的记录"""
        teacher, cls = _create_teacher_with_class(db, "review_teacher")
        stu = _create_student_in_class(db, "review_stu2", cls)

        now = datetime.utcnow()
        task = CheckinTask(
            class_id=cls.id, creator_id=teacher.id,
            checkin_type="dorm", title="审核状态测试",
            start_at=now - timedelta(hours=1),
            end_at=now + timedelta(hours=5),
            status="published",
        )
        db.add(task)
        db.flush()

        # 已 approved 的打卡
        checkin = Checkin(task_id=task.id, user_id=stu.id, content="已经审核通过的打卡内容记录", status="approved")
        db.add(checkin)
        db.commit()

        token = create_access_token(teacher.id)
        resp = client.post(f"/api/teacher/review/{checkin.id}", headers={"Authorization": f"Bearer {token}"}, json={
            "action": "rejected",
            "comment": "再次审核",
        })
        assert resp.status_code == 422


class TestTeacherStats:
    """测试：统计"""

    def test_completion_rate(self, client: TestClient, db: Session):
        """任务完成率统计正确"""
        teacher, cls = _create_teacher_with_class(db, "stats_teacher")
        stu1 = _create_student_in_class(db, "stats_stu1", cls)
        stu2 = _create_student_in_class(db, "stats_stu2", cls)
        stu3 = _create_student_in_class(db, "stats_stu3", cls)

        now = datetime.utcnow()
        task = CheckinTask(
            class_id=cls.id, creator_id=teacher.id,
            checkin_type="class", title="统计测试任务",
            start_at=now - timedelta(hours=2),
            end_at=now + timedelta(hours=5),
            status="published",
        )
        db.add(task)
        db.flush()

        # 2/3 学生提交
        db.add(Checkin(task_id=task.id, user_id=stu1.id, content="学生1的打卡记录提交内容"))
        db.add(Checkin(task_id=task.id, user_id=stu2.id, content="学生2的打卡记录提交内容"))
        db.commit()

        token = create_access_token(teacher.id)
        resp = client.get(f"/api/teacher/checkins?task_id={task.id}", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["stats"]["total_students"] == 3
        assert data["stats"]["checked_in"] == 2
        assert data["stats"]["rate"] == "67%"

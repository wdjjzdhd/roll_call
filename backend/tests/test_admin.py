"""测试：管理员端"""
from datetime import datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.class_ import Class
from app.models.class_member import ClassMember
from app.models.checkin_task import CheckinTask
from app.models.checkin import Checkin
from app.models.checkin_review import CheckinReview
from app.services.auth_service import hash_password
from app.middleware.auth import create_access_token


def _create_admin(db: Session, username: str, role: str = "admin") -> User:
    user = db.query(User).filter(User.username == username).first()
    if not user:
        user = User(
            username=username,
            password_hash=hash_password("123456"),
            real_name=username,
            role=role,
        )
        db.add(user)
        db.flush()
    return user


class TestAdminPermissions:
    """测试：管理员权限"""

    def test_normal_admin_cannot_create_admin(self, client: TestClient, db: Session):
        """普通管理员不能创建管理员"""
        admin = _create_admin(db, "normal_admin", "admin")
        db.commit()

        token = create_access_token(admin.id)
        resp = client.post("/api/admin/admins", headers={"Authorization": f"Bearer {token}"}, json={
            "username": "new_admin_test",
            "password": "123456",
            "real_name": "新管理员",
        })
        assert resp.status_code == 403

    def test_super_admin_can_create_admin(self, client: TestClient, db: Session):
        """超级管理员可以创建管理员"""
        super_admin = _create_admin(db, "super_test", "super_admin")
        db.commit()

        token = create_access_token(super_admin.id)
        resp = client.post("/api/admin/admins", headers={"Authorization": f"Bearer {token}"}, json={
            "username": "new_admin_from_super",
            "password": "123456",
            "real_name": "超管创建的管理员",
        })
        assert resp.status_code == 201
        data = resp.json()
        assert data["role"] == "admin"
        assert data["username"] == "new_admin_from_super"


class TestUserManagement:
    """测试：用户管理"""

    def test_set_user_status(self, client: TestClient, db: Session):
        """停用/启用用户"""
        admin = _create_admin(db, "status_admin", "admin")
        cls = Class(code="STATUS01", name="状态测试班", enrollment_year=2022)
        db.add(cls)
        db.flush()
        user = User(
            username="status_test_user",
            password_hash=hash_password("123456"),
            real_name="状态测试",
            role="student",
        )
        db.add(user)
        db.flush()
        db.add(ClassMember(class_id=cls.id, user_id=user.id, member_role="student"))
        db.commit()

        token = create_access_token(admin.id)
        # 停用
        resp = client.post(
            f"/api/admin/users/{user.id}/status",
            headers={"Authorization": f"Bearer {token}"},
            json={"is_active": False},
        )
        assert resp.status_code == 200
        assert resp.json()["is_active"] == False

        # 重新启用
        resp = client.post(
            f"/api/admin/users/{user.id}/status",
            headers={"Authorization": f"Bearer {token}"},
            json={"is_active": True},
        )
        assert resp.status_code == 200
        assert resp.json()["is_active"] == True

    def test_reset_password(self, client: TestClient, db: Session):
        """密码重置有效"""
        admin = _create_admin(db, "pwd_admin", "admin")
        cls = Class(code="PWD01", name="密码测试班", enrollment_year=2022)
        db.add(cls)
        db.flush()
        user = User(
            username="pwd_test_user",
            password_hash=hash_password("old_password"),
            real_name="密码测试",
            role="teacher",
        )
        db.add(user)
        db.flush()
        db.add(ClassMember(class_id=cls.id, user_id=user.id, member_role="teacher"))
        db.commit()

        token = create_access_token(admin.id)
        resp = client.post(
            f"/api/admin/users/{user.id}/reset-password",
            headers={"Authorization": f"Bearer {token}"},
            json={"password": "new_secure_password"},
        )
        assert resp.status_code == 200
        assert resp.json()["message"] == "密码已重置"

        # 验证新密码可用
        resp = client.post("/api/login", json={
            "username": "pwd_test_user",
            "password": "new_secure_password",
        })
        assert resp.status_code == 200


class TestAdminCheckins:
    """测试：管理员查看全量打卡"""

    def test_admin_checkins_filtering(self, client: TestClient, db: Session):
        """管理员全量打卡筛选"""
        admin = _create_admin(db, "checkin_admin", "admin")
        cls = Class(code="FILTER01", name="筛选测试班", enrollment_year=2022)
        db.add(cls)
        db.flush()

        student = User(
            username="filter_stu",
            password_hash=hash_password("123456"),
            real_name="筛选学生",
            role="student",
        )
        db.add(student)
        db.flush()
        db.add(ClassMember(class_id=cls.id, user_id=student.id, member_role="student"))
        db.flush()

        now = datetime.utcnow()
        task = CheckinTask(
            class_id=cls.id, creator_id=admin.id,
            checkin_type="dorm", title="筛选测试任务",
            start_at=now - timedelta(hours=2),
            end_at=now + timedelta(hours=5),
            status="published",
        )
        db.add(task)
        db.flush()

        checkin = Checkin(
            task_id=task.id, user_id=student.id,
            content="筛选测试打卡内容，需要至少十个字以上才行",
            status="pending",
        )
        db.add(checkin)
        db.commit()

        token = create_access_token(admin.id)

        # 按状态筛选
        resp = client.get(
            "/api/admin/checkins?status=pending",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] >= 1
        for item in data["items"]:
            assert item["status"] == "pending"

        # 按班级筛选
        resp = client.get(
            "/api/admin/checkins?class_name=筛选测试班",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200

        # 按类型筛选
        resp = client.get(
            "/api/admin/checkins?checkin_type=dorm",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200


class TestAuthenticatedAccess:
    """测试：认证后才能访问"""

    def test_me_endpoint(self, client: TestClient, db: Session):
        """获取当前用户信息"""
        user = _create_admin(db, "me_test_user", "student")
        db.commit()

        token = create_access_token(user.id)
        resp = client.get("/api/me", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        assert resp.json()["username"] == "me_test_user"

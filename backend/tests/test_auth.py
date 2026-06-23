"""测试：认证相关"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.class_ import Class
from app.models.class_member import ClassMember
from app.services.auth_service import hash_password


def _create_class(db: Session, code: str, name: str):
    cls = db.query(Class).filter(Class.code == code).first()
    if not cls:
        cls = Class(code=code, name=name, enrollment_year=2022)
        db.add(cls)
        db.flush()
    return cls


def _create_user(
    db: Session,
    username: str,
    real_name: str,
    role: str,
    password: str = "123456",
    is_active: bool = True,
    class_name: str | None = None,
    class_obj: Class | None = None,
):
    existing = db.query(User).filter(User.username == username).first()
    if existing:
        return existing
    user = User(
        username=username,
        password_hash=hash_password(password),
        real_name=real_name,
        role=role,
        is_active=is_active,
    )
    db.add(user)
    db.flush()

    if class_name and class_obj:
        member = ClassMember(
            class_id=class_obj.id,
            user_id=user.id,
            member_role=role,
            is_active=True,
        )
        db.add(member)
        db.flush()

    return user


class TestRegistration:
    """测试：注册"""

    def test_student_registration(self, client: TestClient, db: Session):
        """学生注册成功"""
        cls = _create_class(db, "TEST01", "测试班级01班")
        db.commit()

        resp = client.post("/api/register", json={
            "username": "test_stu_reg",
            "password": "123456",
            "confirm_password": "123456",
            "real_name": "测试学生",
            "role": "student",
            "class_name": "测试班级01班",
        })
        assert resp.status_code == 201
        data = resp.json()
        assert data["username"] == "test_stu_reg"
        assert data["role"] == "student"
        assert data["class_name"] == "测试班级01班"

    def test_teacher_registration(self, client: TestClient, db: Session):
        """教师注册成功"""
        cls = _create_class(db, "TEST02", "测试班级02班")
        db.commit()

        resp = client.post("/api/register", json={
            "username": "test_teacher_reg",
            "password": "123456",
            "confirm_password": "123456",
            "real_name": "测试教师",
            "role": "teacher",
            "class_name": "测试班级02班",
        })
        assert resp.status_code == 201
        assert resp.json()["role"] == "teacher"

    def test_admin_rejected(self, client: TestClient, db: Session):
        """公开注册管理员被拒绝"""
        _create_class(db, "TEST03", "测试班级03班")
        db.commit()

        resp = client.post("/api/register", json={
            "username": "test_admin_reg",
            "password": "123456",
            "confirm_password": "123456",
            "real_name": "假管理员",
            "role": "admin",
            "class_name": "测试班级03班",
        })
        assert resp.status_code == 422

    def test_nonexistent_class_rejected(self, client: TestClient):
        """不存在的班级拒绝注册"""
        resp = client.post("/api/register", json={
            "username": "no_class_user",
            "password": "123456",
            "confirm_password": "123456",
            "real_name": "无班级",
            "role": "student",
            "class_name": "不存在的班级",
        })
        assert resp.status_code == 422
        assert "班级不存在" in resp.json()["detail"]


class TestLogin:
    """测试：登录"""

    def test_login_success(self, client: TestClient, db: Session):
        """登录成功"""
        _create_user(db, "login_test", "登录测试", "student", "123456")
        db.commit()

        resp = client.post("/api/login", json={
            "username": "login_test",
            "password": "123456",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["expires_in"] == 7200
        assert data["user"]["username"] == "login_test"

    def test_wrong_password(self, client: TestClient, db: Session):
        """密码错误返回 401"""
        _create_user(db, "wrong_pwd_test", "密码测试", "student", "123456")
        db.commit()

        resp = client.post("/api/login", json={
            "username": "wrong_pwd_test",
            "password": "wrongpassword",
        })
        assert resp.status_code == 401

    def test_disabled_user_rejected(self, client: TestClient, db: Session):
        """停用账号拒绝登录"""
        _create_user(db, "disabled_user", "停用账号", "student", "123456", is_active=False)
        db.commit()

        resp = client.post("/api/login", json={
            "username": "disabled_user",
            "password": "123456",
        })
        assert resp.status_code == 403
        assert "停用" in resp.json()["detail"]


class TestAuthMiddleware:
    """测试：认证中间件"""

    def test_unauthorized_access(self, client: TestClient):
        """未认证访问受保护接口"""
        resp = client.get("/api/me")
        assert resp.status_code == 401

    def test_disabled_token_after_status_change(self, client: TestClient, db: Session):
        """停用后 token 立即失效"""
        user = _create_user(db, "token_disable", "Token停用", "student", "123456")
        db.commit()

        # 先登录
        resp = client.post("/api/login", json={
            "username": "token_disable",
            "password": "123456",
        })
        token = resp.json()["access_token"]

        # 停用账号
        user.is_active = False
        db.commit()

        # 用之前的 token 访问
        resp = client.get("/api/me", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 403

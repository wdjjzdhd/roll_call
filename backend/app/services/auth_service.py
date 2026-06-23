import logging

from fastapi import HTTPException
from passlib.hash import argon2
from sqlalchemy.orm import Session

from app.middleware.auth import create_access_token
from app.models.user import User
from app.models.class_ import Class
from app.models.class_member import ClassMember
from app.repositories.user_repo import UserRepo
from app.repositories.class_repo import ClassRepo
from app.schemas.auth import UserOut, LoginResponse

logger = logging.getLogger("app.services.auth")

# Argon2 密码哈希
def hash_password(password: str) -> str:
    return argon2.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return argon2.verify(password, password_hash)


def _user_to_out(user: User, db: Session) -> UserOut:
    """将 User 模型转换为输出 Schema，附带 class_name"""
    class_name: str | None = None
    if user.role in ("student", "teacher"):
        class_repo = ClassRepo(db)
        member = class_repo.get_active_member(user.id)
        if member:
            cls = class_repo.get_by_id(member.class_id)
            if cls:
                class_name = cls.name

    return UserOut(
        id=user.id,
        username=user.username,
        real_name=user.real_name,
        role=user.role,
        class_name=class_name,
        is_active=user.is_active,
        created_at=user.created_at,
    )


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepo(db)
        self.class_repo = ClassRepo(db)

    def login(self, username: str, password: str) -> LoginResponse:
        user = self.user_repo.get_by_username(username)
        if not user or not verify_password(password, user.password_hash):
            raise HTTPException(status_code=401, detail="用户名或密码错误")
        if not user.is_active:
            raise HTTPException(status_code=403, detail="账号已停用，请联系超级管理员")

        token = create_access_token(user.id)
        user_out = _user_to_out(user, self.db)

        return LoginResponse(
            access_token=token,
            token_type="bearer",
            expires_in=7200,
            user=user_out,
        )

    def register(
        self,
        username: str,
        password: str,
        real_name: str,
        role: str,
        class_name: str,
    ) -> UserOut:
        # 检查用户名唯一
        existing = self.user_repo.get_by_username(username)
        if existing:
            raise HTTPException(status_code=409, detail="用户名已被注册")

        # 班级必须存在
        cls = self.class_repo.get_by_name(class_name)
        if not cls:
            raise HTTPException(status_code=422, detail="班级不存在，请联系管理员")

        # 事务中创建用户和班级成员关系
        user = User(
            username=username,
            password_hash=hash_password(password),
            real_name=real_name,
            role=role,
            is_active=True,
        )
        self.user_repo.create(user)

        member = ClassMember(
            class_id=cls.id,
            user_id=user.id,
            member_role=role,
            is_active=True,
        )
        self.class_repo.add_member(member)

        self.db.commit()

        logger.info("新用户注册: username=%s, role=%s, class=%s", username, role, class_name)
        return _user_to_out(user, self.db)

    def get_me(self, user: User) -> UserOut:
        return _user_to_out(user, self.db)

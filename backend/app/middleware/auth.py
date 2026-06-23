import logging
from datetime import datetime, timezone, timedelta

import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.config import JWT_SECRET_KEY, JWT_EXPIRE_MINUTES
from app.database import get_db
from app.models.user import User

logger = logging.getLogger("app.middleware.auth")
security = HTTPBearer(auto_error=False)

ALGORITHM = "HS256"


def create_access_token(user_id: int) -> str:
    """生成 JWT，有效期 2 小时"""
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE_MINUTES),
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=ALGORITHM)


def verify_token(token: str) -> int:
    """验证 JWT，返回 user_id"""
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[ALGORITHM])
        return int(payload["sub"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="登录已过期")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token 无效")


def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    """获取当前认证用户，检查账号是否启用"""
    if credentials is None:
        raise HTTPException(status_code=401, detail="请先登录")

    user_id = verify_token(credentials.credentials)
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(status_code=401, detail="用户不存在")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="账号已停用，请联系超级管理员")

    return user


def require_role(*roles: str):
    """角色权限校验依赖"""

    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="没有权限执行此操作")
        return user

    return checker


# 便捷别名
require_admin = require_role("admin", "super_admin")
require_super_admin = require_role("super_admin")
require_teacher = require_role("teacher")
require_student = require_role("student")

from datetime import datetime

from pydantic import BaseModel, field_validator


class LoginRequest(BaseModel):
    username: str
    password: str


class RegisterRequest(BaseModel):
    username: str
    password: str
    confirm_password: str
    real_name: str
    role: str  # student or teacher
    class_name: str

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("密码至少 6 位")
        return v

    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v: str, info) -> str:
        password = info.data.get("password")
        if v != password:
            raise ValueError("两次密码不一致")
        return v

    @field_validator("role")
    @classmethod
    def role_must_be_student_or_teacher(cls, v: str) -> str:
        if v not in ("student", "teacher"):
            raise ValueError("公开注册仅允许 student 或 teacher")
        return v


class UserOut(BaseModel):
    id: int
    username: str
    real_name: str
    role: str
    class_name: str | None = None
    is_active: bool
    created_at: datetime


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserOut


class TokenPayload(BaseModel):
    sub: str  # user_id as string
    exp: int

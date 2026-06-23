from pydantic import BaseModel, field_validator


class DashboardDayItem(BaseModel):
    date: str
    count: int


class DashboardStats(BaseModel):
    active_students: int
    active_teachers: int
    today_checkins: int
    pending_reviews: int
    today_rate: str
    recent_days: list[DashboardDayItem]


class UserCreate(BaseModel):
    username: str
    password: str
    real_name: str
    role: str  # student or teacher
    class_name: str

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("密码至少 6 位")
        return v

    @field_validator("role")
    @classmethod
    def role_valid(cls, v: str) -> str:
        if v not in ("student", "teacher"):
            raise ValueError("只能创建学生或教师账号")
        return v


class UserUpdate(BaseModel):
    real_name: str | None = None
    role: str | None = None
    class_name: str | None = None

    @field_validator("role")
    @classmethod
    def role_valid(cls, v: str | None) -> str | None:
        if v is not None and v not in ("student", "teacher"):
            raise ValueError("角色无效")
        return v


class UserStatusUpdate(BaseModel):
    is_active: bool


class PasswordReset(BaseModel):
    password: str

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("密码至少 6 位")
        return v


class AdminCreate(BaseModel):
    username: str
    password: str
    real_name: str

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("密码至少 6 位")
        return v

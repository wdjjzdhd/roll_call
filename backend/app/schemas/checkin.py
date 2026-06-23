from datetime import datetime

from pydantic import BaseModel, field_validator


class CheckinCreate(BaseModel):
    task_id: int
    content: str

    @field_validator("content")
    @classmethod
    def content_min_length(cls, v: str) -> str:
        trimmed = v.strip()
        if len(trimmed) < 10:
            raise ValueError("打卡内容至少 10 个字")
        return trimmed


class CheckinCreateResponse(BaseModel):
    id: int
    message: str


class CheckinOut(BaseModel):
    id: int
    task_id: int
    task_title: str
    user_id: int
    checkin_type: str
    content: str
    status: str
    created_at: datetime
    review_comment: str | None = None


class StudentCheckinOut(BaseModel):
    """学生自己的打卡历史（不含敏感信息）"""
    id: int
    task_id: int
    task_title: str
    user_id: int
    checkin_type: str
    content: str
    status: str
    created_at: datetime
    review_comment: str | None = None


class TeacherCheckinOut(BaseModel):
    """教师视角的打卡记录"""
    id: int
    task_id: int
    task_title: str
    user_id: int
    username: str
    real_name: str
    class_name: str
    checkin_type: str
    content: str
    status: str
    created_at: datetime


class AdminCheckinOut(BaseModel):
    """管理员视角的打卡记录"""
    id: int
    task_id: int
    task_title: str
    user_id: int
    username: str
    real_name: str
    class_name: str
    checkin_type: str
    content: str
    status: str
    created_at: datetime
    review_comment: str | None = None
    reviewer_name: str | None = None


class TeacherStats(BaseModel):
    total_students: int
    checked_in: int
    rate: str


class TeacherCheckinResponse(BaseModel):
    stats: TeacherStats
    total: int
    page: int
    page_size: int
    items: list[TeacherCheckinOut]


class ReviewAction(BaseModel):
    action: str  # approved or rejected
    comment: str = ""

from datetime import datetime

from pydantic import BaseModel


class TaskOut(BaseModel):
    id: int
    teacher_id: int
    class_name: str
    checkin_type: str
    title: str
    description: str
    start_at: datetime
    end_at: datetime
    is_required: bool
    is_closed: bool
    created_at: datetime


class TaskCreate(BaseModel):
    checkin_type: str
    title: str
    description: str = ""
    start_at: datetime
    end_at: datetime
    is_required: bool = True


class MyCheckinBrief(BaseModel):
    id: int
    status: str


class StudentTaskOut(BaseModel):
    id: int
    teacher_id: int
    class_name: str
    checkin_type: str
    title: str
    description: str
    start_at: datetime
    end_at: datetime
    is_required: bool
    is_closed: bool
    created_at: datetime
    my_checkin: MyCheckinBrief | None = None

from sqlalchemy.orm import Session

from app.models.class_ import Class
from app.models.class_member import ClassMember


class ClassRepo:
    def __init__(self, db: Session):
        self.db = db

    def get_by_name(self, name: str) -> Class | None:
        return self.db.query(Class).filter(Class.name == name).first()

    def get_by_id(self, class_id: int) -> Class | None:
        return self.db.query(Class).filter(Class.id == class_id).first()

    def create(self, cls: Class) -> Class:
        self.db.add(cls)
        self.db.flush()
        return cls

    def get_active_member(self, user_id: int) -> ClassMember | None:
        """返回用户第一个有效班级成员关系"""
        return (
            self.db.query(ClassMember)
            .filter(
                ClassMember.user_id == user_id,
                ClassMember.is_active == True,
            )
            .first()
        )

    def get_member(self, user_id: int, class_id: int) -> ClassMember | None:
        return (
            self.db.query(ClassMember)
            .filter(
                ClassMember.user_id == user_id,
                ClassMember.class_id == class_id,
                ClassMember.is_active == True,
            )
            .first()
        )

    def add_member(self, member: ClassMember) -> ClassMember:
        self.db.add(member)
        self.db.flush()
        return member

    def count_active_students(self, class_id: int) -> int:
        return (
            self.db.query(ClassMember)
            .filter(
                ClassMember.class_id == class_id,
                ClassMember.member_role == "student",
                ClassMember.is_active == True,
            )
            .count()
        )

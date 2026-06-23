from sqlalchemy.orm import Session

from app.models.user import User


class UserRepo:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.query(User).filter(User.id == user_id).first()

    def get_by_username(self, username: str) -> User | None:
        return self.db.query(User).filter(User.username == username).first()

    def create(self, user: User) -> User:
        self.db.add(user)
        self.db.flush()
        return user

    def update(self, user: User) -> User:
        self.db.flush()
        return user

    def list_users(
        self,
        roles: list[str] | None = None,
        keyword: str | None = None,
        role_filter: str | None = None,
        is_active: bool | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[User], int]:
        q = self.db.query(User)

        if roles:
            q = q.filter(User.role.in_(roles))

        if role_filter:
            q = q.filter(User.role == role_filter)

        if is_active is not None:
            q = q.filter(User.is_active == is_active)

        if keyword:
            like = f"%{keyword}%"
            q = q.filter(
                (User.username.ilike(like))
                | (User.real_name.ilike(like))
            )

        total = q.count()
        items = (
            q.order_by(User.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total

    def count_active_by_role(self, role: str) -> int:
        return (
            self.db.query(User)
            .filter(User.role == role, User.is_active == True)
            .count()
        )

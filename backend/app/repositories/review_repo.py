from sqlalchemy.orm import Session

from app.models.checkin_review import CheckinReview


class ReviewRepo:
    def __init__(self, db: Session):
        self.db = db

    def create(self, review: CheckinReview) -> CheckinReview:
        self.db.add(review)
        self.db.flush()
        return review

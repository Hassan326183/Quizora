from database import db
from models import User, Course, Enrollment, ParentLink, Attempt, BankQuestion

class UserRepository:
    @staticmethod
    def get(uid):
        return db.session.get(User, uid)

    @staticmethod
    def get_or_404(uid):
        return db.get_or_404(User, uid)

    @staticmethod
    def by_email(email):
        return User.query.filter_by(email=email).first()

    @staticmethod
    def all():
        return User.query.order_by(User.name).all()

    @staticmethod
    def create(**fields):
        user = User(**fields)
        db.session.add(user)
        db.session.commit()
        return user

    @staticmethod
    def save():
        db.session.commit()

    @staticmethod
    def has_role_records(uid):
        return any((Course.query.filter_by(instructor_id=uid).first(),
                    Enrollment.query.filter_by(user_id=uid).first(),
                    ParentLink.query.filter((ParentLink.parent_id==uid)|(ParentLink.student_id==uid)).first(),
                    Attempt.query.filter_by(student_id=uid).first(),
                    BankQuestion.query.filter_by(instructor_id=uid).first()))


def ensure_approval_column():
    # Upgrade existing databases without deleting any accounts.
    from sqlalchemy import inspect, text
    with db.engine.begin() as connection:
        if 'approval_status' not in {c['name'] for c in inspect(connection).get_columns('user')}:
            connection.execute(text("ALTER TABLE \"user\" ADD COLUMN approval_status VARCHAR(20) NOT NULL DEFAULT 'approved'"))

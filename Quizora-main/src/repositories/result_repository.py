
from database import db
from models import Result, Attempt, User


class ResultRepository:

    @staticmethod
    def get_quiz_results(quiz_id):

        return (
            db.session.query(Result, Attempt, User)
            .join(
                Attempt,
                Result.attempt_id == Attempt.attempt_id
            )
            .join(
                User,
                Attempt.student_id == User.user_id
            )
            .filter(
                Attempt.quiz_id == quiz_id,
                Attempt.status == 'submitted'
            )
            .order_by(
                Result.percentage.desc()
            )
            .all()
        )

from database import db
from models import Attempt, Result, utc_now

class GradingRepository:
    @staticmethod
    def finalize(attempt, score, total):
        claimed = Attempt.query.filter_by(attempt_id=attempt.attempt_id, status='in_progress').update(
            {'status': 'submitted', 'submitted_at': utc_now()}, synchronize_session=False)
        if not claimed:
            db.session.rollback()
            return
        db.session.add(Result(attempt_id=attempt.attempt_id, score=score,
                              total_marks=total, percentage=score*100/total if total else 0))
        db.session.commit()

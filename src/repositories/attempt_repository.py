from database import db
from models import Enrollment, Quiz, Attempt, Answer, Option

class AttemptRepository:
    @staticmethod
    def enrolled(uid,cid): return Enrollment.query.filter_by(user_id=uid,course_id=cid).first() is not None
    @staticmethod
    def require(model,uid): return db.get_or_404(model,uid)
    @staticmethod
    def published(): return Quiz.query.filter_by(is_published=True).all()
    @staticmethod
    def find(uid,qid): return Attempt.query.filter_by(student_id=uid,quiz_id=qid).first()
    @staticmethod
    def start(uid,qid):
        a=Attempt(student_id=uid,quiz_id=qid)
        db.session.add(a); db.session.commit()
        return a
    @staticmethod
    def option(oid): return db.session.get(Option,oid)
    @staticmethod
    def save_answer(aid,qid,oid):
        a=Answer.query.filter_by(attempt_id=aid,question_id=qid).first()
        if not a:
            a=Answer(attempt_id=aid,question_id=qid); db.session.add(a)
        a.selected_option_id=oid
    @staticmethod
    def commit(): db.session.commit()
    @staticmethod
    def refresh_answers(a):
        db.session.flush(); db.session.expire(a,['answers'])
    @staticmethod
    def history(uid): return Attempt.query.filter_by(student_id=uid).order_by(Attempt.started_at.desc()).all()
    @staticmethod
    def in_progress(): return Attempt.query.filter_by(status='in_progress').all()

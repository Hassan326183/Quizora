from database import db
from models import User, ParentLink, Result, Attempt, Quiz, Course, RegradeRequest, Notification
class FamilyRepository:
    @staticmethod
    def get(model, uid): return db.session.get(model, uid)
    @staticmethod
    def require(model, uid): return db.get_or_404(model, uid)
    @staticmethod
    def add(obj): db.session.add(obj)
    @staticmethod
    def delete(obj): db.session.delete(obj)
    @staticmethod
    def commit(): db.session.commit()
    @staticmethod
    def users(role): return User.query.filter_by(role=role).all()
    @staticmethod
    def links(**kwargs): return ParentLink.query.filter_by(**kwargs).all()
    @staticmethod
    def results(student): return Result.query.join(Attempt).filter(Attempt.student_id==student).all()
    @staticmethod
    def notifications(**kwargs): return Notification.query.filter_by(**kwargs).all()
    @staticmethod
    def pending(rid): return RegradeRequest.query.filter_by(result_id=rid,status='pending').first()
    @staticmethod
    def requests(ids): return RegradeRequest.query.filter(RegradeRequest.result_id.in_(ids)).all()
    @staticmethod
    def instructor_items(uid): return RegradeRequest.query.join(Result, RegradeRequest.result_id==Result.result_id).join(Attempt).join(Quiz).join(Course).filter(Course.instructor_id==uid).all()

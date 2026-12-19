from database import db
from models import Enrollment, User, Course

class EnrollmentRepository:
    @staticmethod
    def all():
        return db.session.query(Enrollment, User, Course).join(User, Enrollment.user_id == User.user_id).join(Course, Enrollment.course_id == Course.course_id).all()

    @staticmethod
    def exists(uid, cid):
        return Enrollment.query.filter_by(user_id=uid, course_id=cid).first() is not None

    @staticmethod
    def add(uid, cid):
        db.session.add(Enrollment(user_id=uid, course_id=cid))
        db.session.commit()

    @staticmethod
    def withdraw(eid):
        enrollment = db.get_or_404(Enrollment, eid)
        db.session.delete(enrollment)
        db.session.commit()

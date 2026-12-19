from database import db
from models import Course, User, Quiz, Enrollment

class CourseRepository:
    @staticmethod
    def all():
        return Course.query.order_by(Course.course_name).all()

    @staticmethod
    def users(role):
        return User.query.filter_by(role=role).all()

    @staticmethod
    def user(uid):
        return db.session.get(User, uid) if uid else None

    @staticmethod
    def get(cid):
        return db.session.get(Course, cid) if cid else None

    @staticmethod
    def save(cid, name, description, instructor_id):
        course = db.get_or_404(Course, cid) if cid else Course()
        course.course_name = name
        course.description = description
        course.instructor_id = instructor_id
        db.session.add(course)
        db.session.commit()
        return course

    @staticmethod
    def delete(cid):
        course = db.get_or_404(Course, cid)
        if Quiz.query.filter_by(course_id=cid).first() or Enrollment.query.filter_by(course_id=cid).first():
            return False
        db.session.delete(course)
        db.session.commit()
        return True

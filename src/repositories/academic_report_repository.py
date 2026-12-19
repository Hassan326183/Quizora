from models import User, Course, Enrollment, Quiz, Attempt, Result

class AcademicReportRepository:
    @staticmethod
    def summary():
        counts = {role: User.query.filter_by(role=role).count() for role in ('Admin', 'Instructor', 'Student', 'Parent')}
        totals = {'Courses': Course.query.count(), 'Enrollments': Enrollment.query.count(), 'Quizzes': Quiz.query.count(), 'Submitted attempts': Attempt.query.filter_by(status='submitted').count(), 'Results': Result.query.count()}
        rows = []
        for course in Course.query.order_by(Course.course_name).all():
            results = Result.query.join(Attempt).join(Quiz).filter(Quiz.course_id == course.course_id).all()
            rows.append((course.course_name, Enrollment.query.filter_by(course_id=course.course_id).count(), Quiz.query.filter_by(course_id=course.course_id).count(), len(results), round(sum(float(r.percentage) for r in results)/len(results), 2) if results else None))
        return counts, totals, rows


from database import db


# 1. User Table
class User(db.Model):
    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(30), nullable=False)


# 2. Course Table
class Course(db.Model):
    course_id = db.Column(db.Integer, primary_key=True)
    course_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)


# 3. Enrollment Table
class Enrollment(db.Model):
    enrollment_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("course.course_id"), nullable=False)


# 4. ParentLink Table
class ParentLink(db.Model):
    link_id = db.Column(db.Integer, primary_key=True)
    parent_id = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=False)


# 5. Quiz Table
class Quiz(db.Model):
    quiz_id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("course.course_id"), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    duration = db.Column(db.Integer, nullable=False)


# 6. Question Table
class Question(db.Model):
    question_id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quiz.quiz_id"), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    marks = db.Column(db.Numeric(5, 2), nullable=False)


# 7. Attempt Table
class Attempt(db.Model):
    attempt_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quiz.quiz_id"), nullable=False)
    status = db.Column(db.String(30), nullable=False)


# 8. Answer Table
class Answer(db.Model):
    answer_id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey("attempt.attempt_id"), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey("question.question_id"), nullable=False)
    answer_text = db.Column(db.Text)


# 9. Result Table
class Result(db.Model):
    result_id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(
        db.Integer, db.ForeignKey("attempt.attempt_id"),
        nullable=False, unique=True
    )
    score = db.Column(db.Numeric(6, 2), nullable=False)
    total_marks = db.Column(db.Numeric(6, 2), nullable=False)


# 10. RegradeRequest Table
class RegradeRequest(db.Model):
    request_id = db.Column(db.Integer, primary_key=True)
    result_id = db.Column(db.Integer, db.ForeignKey("result.result_id"), nullable=False)
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(30), nullable=False)


# 11. Notification Table
class Notification(db.Model):
    notification_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=False)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(30), nullable=False)

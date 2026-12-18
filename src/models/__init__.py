
from database import db
from datetime import datetime, timedelta, timezone


def utc_now():
    # Naive UTC time, so it compares cleanly with what SQLite stores.
    return datetime.now(timezone.utc).replace(tzinfo=None)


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
    instructor_id = db.Column(db.Integer, db.ForeignKey("user.user_id"))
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
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime, nullable=False)
    is_published = db.Column(db.Boolean, nullable=False, default=False)
    results_release_time = db.Column(db.DateTime)  # correct answers stay hidden until then
    course = db.relationship("Course", backref="quizzes")


# 6. Question Table
class Question(db.Model):
    question_id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quiz.quiz_id"), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    marks = db.Column(db.Numeric(5, 2), nullable=False)
    question_type = db.Column(db.String(20), nullable=False, default="MCQ")  # MCQ or TF
    quiz = db.relationship("Quiz", backref="questions")


class Option(db.Model):
    __tablename__ = "question_option"
    option_id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey("question.question_id"), nullable=False)
    option_text = db.Column(db.String(255), nullable=False)
    is_correct = db.Column(db.Boolean, nullable=False, default=False)
    question = db.relationship("Question", backref="options")





    


# 7. Attempt Table
class Attempt(db.Model):
    attempt_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quiz.quiz_id"), nullable=False)
    status = db.Column(db.String(30), nullable=False, default="in_progress")
    started_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    submitted_at = db.Column(db.DateTime)

    # One attempt per student per quiz: the database itself blocks a second one.
    __table_args__ = (db.UniqueConstraint("student_id", "quiz_id", name="one_attempt_per_quiz"),)

    quiz = db.relationship("Quiz", backref="attempts")
    answers = db.relationship("Answer", backref="attempt", cascade="all, delete-orphan")

    def deadline(self):
        return min(self.started_at + timedelta(minutes=self.quiz.duration), self.quiz.end_date)

    def seconds_left(self, now=None):
        now = now or utc_now()
        return max(0, int((self.deadline() - now).total_seconds()))

    def is_expired(self, now=None):
        now = now or utc_now()
        return now >= self.deadline()

    def is_submitted(self):
        return self.status == "submitted"

    def mark_submitted(self, now=None):
        if self.is_submitted():
            raise ValueError("This attempt was already submitted.")
        self.status = "submitted"
        self.submitted_at = now or utc_now()


#PHASE 5
class BankQuestion(db.Model):
    bank_question_id = db.Column(db.Integer, primary_key=True)

    instructor_id = db.Column(
        db.Integer,
        db.ForeignKey("user.user_id"),
        nullable=False
    )

    question_text = db.Column(db.Text, nullable=False)
    marks = db.Column(db.Numeric(5, 2), nullable=False)

    question_type = db.Column(
        db.String(20),
        nullable=False,
        default="MCQ"
    )

    options = db.relationship(
        "BankOption",
        backref="bank_question",
        cascade="all, delete-orphan"
    )

class BankOption(db.Model):
    bank_option_id = db.Column(db.Integer, primary_key=True)

    bank_question_id = db.Column(
        db.Integer,
        db.ForeignKey("bank_question.bank_question_id"),
        nullable=False
    )

    option_text = db.Column(db.String(255), nullable=False)

    is_correct = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    
class Answer(db.Model):
    answer_id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey("attempt.attempt_id"), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey("question.question_id"), nullable=False)
    selected_option_id = db.Column(db.Integer, db.ForeignKey("question_option.option_id"))  # empty = unanswered
    is_correct = db.Column(db.Boolean, nullable=False, default=False)

    __table_args__ = (db.UniqueConstraint("attempt_id", "question_id", name="one_answer_per_question"),)

    question = db.relationship("Question")
    selected_option = db.relationship("Option")


class Result(db.Model):
    result_id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey("attempt.attempt_id"), nullable=False, unique=True)
    score = db.Column(db.Numeric(6, 2), nullable=False)
    total_marks = db.Column(db.Numeric(6, 2), nullable=False)
    percentage = db.Column(db.Numeric(5, 2), nullable=False, default=0)

    attempt = db.relationship("Attempt", backref=db.backref("result", uselist=False))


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


from decimal import Decimal
def grade(a):
    if a.is_submitted(): return
    selected={x.question_id:x for x in a.answers}; score=Decimal(0); total=Decimal(0)
    for q in a.quiz.questions:
        total+=q.marks; answer=selected.get(q.question_id)
        if answer:
            answer.is_correct=bool(answer.selected_option and answer.selected_option.is_correct)
            if answer.is_correct: score+=q.marks
    claimed = Attempt.query.filter_by(attempt_id=a.attempt_id, status='in_progress').update({'status':'submitted','submitted_at':utc_now()}, synchronize_session=False)
    if not claimed:
        db.session.rollback()
        return
    db.session.add(Result(attempt_id=a.attempt_id,score=score,total_marks=total,percentage=score*100/total if total else 0))
    db.session.commit()

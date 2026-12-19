"""Create or update the local development database.
Run from the project root: python deployment/seed_dev.py
Existing data is retained unless --reset is supplied.
"""
import os
import sys
from datetime import timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from flask import Flask
from werkzeug.security import generate_password_hash
from database import db
from models import Course, Enrollment, Option, Question, Quiz, User, utc_now


def build_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(ROOT, "dev_quizora.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)
    return app


def add_question(quiz, text, marks, qtype, options, correct_index):
    q = Question(quiz_id=quiz.quiz_id, question_text=text, marks=marks, question_type=qtype)
    db.session.add(q)
    db.session.flush()
    for i, option_text in enumerate(options):
        db.session.add(Option(question_id=q.question_id, option_text=option_text,
                              is_correct=(i == correct_index)))


def seed():
    now = utc_now()
    student = User(name="Youssef Hany", email="student@quizora.test", role="Student",
                   password=generate_password_hash("password123"))
    other = User(name="Not Enrolled", email="other@quizora.test", role="Student",
                 password=generate_password_hash("password123"))
    instructor = User(name="Dr. Hassan", email="instructor@quizora.test", role="Instructor",
                      password=generate_password_hash("password123"))
    course = Course(course_name="Software Engineering", description="CSAI 203")
    db.session.add_all([student, other, instructor, course])
    db.session.flush()
    course.instructor_id = instructor.user_id
    db.session.add(Enrollment(user_id=student.user_id, course_id=course.course_id))

    open_quiz = Quiz(course_id=course.course_id, title="Database Systems Quiz", duration=20,
                     start_date=now - timedelta(hours=1), end_date=now + timedelta(days=3),
                     is_published=True, results_release_time=now - timedelta(minutes=1))
    draft_quiz = Quiz(course_id=course.course_id, title="Unpublished Draft Quiz", duration=15,
                      start_date=now - timedelta(hours=1), end_date=now + timedelta(days=3),
                      is_published=False)
    future_quiz = Quiz(course_id=course.course_id, title="Operating Systems Quiz", duration=30,
                       start_date=now + timedelta(days=2), end_date=now + timedelta(days=5),
                       is_published=True)
    db.session.add_all([open_quiz, draft_quiz, future_quiz])
    db.session.flush()

    add_question(open_quiz, "What does SQL stand for?", 2, "MCQ",
                 ["Structured Query Language", "Simple Question Logic",
                  "Sequential Query Layer", "Stored Quiz List"], 0)
    add_question(open_quiz, "Which key uniquely identifies a row in a table?", 2, "MCQ",
                 ["Foreign key", "Primary key", "Index key", "Secondary key"], 1)
    add_question(open_quiz, "A foreign key links one table to another.", 1, "TF", ["True", "False"], 0)
    add_question(open_quiz, "SQLite needs a separate database server.", 1, "TF", ["True", "False"], 1)
    add_question(open_quiz, "Which command removes all rows but keeps the table?", 4, "MCQ",
                 ["DROP TABLE", "DELETE FROM table", "REMOVE TABLE", "CLEAR KEYS"], 1)
    add_question(draft_quiz, "This quiz is not published.", 1, "TF", ["True", "False"], 0)
    add_question(future_quiz, "This quiz has not opened yet.", 1, "TF", ["True", "False"], 0)
    db.session.commit()


def update_instructor():
    instructor = User.query.filter_by(email="instructor@quizora.test", role="Instructor").first()
    if instructor is None:
        raise RuntimeError("Test instructor account not found; no name was updated.")
    instructor.name = "Dr. Hassan"
    db.session.commit()
    db.session.refresh(instructor)
    if instructor.name != "Dr. Hassan":
        raise RuntimeError("Instructor name verification failed.")
    print("Instructor name saved and verified:", instructor.name)


if __name__ == "__main__":
    app = build_app()
    with app.app_context():
        if "--reset" in sys.argv:
            db.drop_all()
        db.create_all()
        if not User.query.first():
            seed()
        update_instructor()
        print("Database:", os.path.join(ROOT, "dev_quizora.db"))
        print("Users:", User.query.count(), "| Quizzes:", Quiz.query.count(),
              "| Questions:", Question.query.count(), "| Options:", Option.query.count())
        print("Test student login: student@quizora.test / password123")
        print("Test instructor login: instructor@quizora.test / password123 (default seed password)")

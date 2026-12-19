
from database import db
from models import Course, Quiz, Question, Option


class QuizRepository:

    @staticmethod
    def get_by_id(quiz_id):

        return db.session.get(Quiz, quiz_id)

    @staticmethod
    def get_courses(instructor_id):

        return Course.query.filter_by(
            instructor_id=instructor_id
        ).all()

    @staticmethod
    def save(quiz, course_id, title, duration,
             start, end, release, published):

        if quiz is None:
            quiz = Quiz()
            db.session.add(quiz)

        quiz.course_id = course_id
        quiz.title = title
        quiz.duration = duration
        quiz.start_date = start
        quiz.end_date = end
        quiz.results_release_time = release

        quiz.is_published = (
            bool(published)
            and bool(quiz.questions)
        )

        db.session.commit()

        return quiz

    @staticmethod
    def add_question(quiz, text, kind, marks,
                     options, correct):

        item = Question(
            quiz=quiz,
            question_text=text,
            question_type=kind,
            marks=marks
        )

        db.session.add(item)
        db.session.flush()

        for i, option in enumerate(options):
            db.session.add(
                Option(
                    question_id=item.question_id,
                    option_text=option,
                    is_correct=(i == correct)
                )
            )

        db.session.commit()

        return item

    @staticmethod
    def assign_question(quiz, bank_item):

        item = Question(
            quiz=quiz,
            question_text=bank_item.question_text,
            marks=bank_item.marks,
            question_type=bank_item.question_type
        )

        db.session.add(item)
        db.session.flush()

        for option in bank_item.options:
            db.session.add(
                Option(
                    question_id=item.question_id,
                    option_text=option.option_text,
                    is_correct=option.is_correct
                )
            )

        db.session.commit()

        return item

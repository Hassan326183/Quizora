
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

    @staticmethod
    def duplicate(source):
        from datetime import timedelta
        from models import utc_now
        start=utc_now()+timedelta(days=1)
        end=start+(source.end_date-source.start_date)
        q=Quiz(course_id=source.course_id,title=('Copy of '+source.title)[:150],duration=source.duration,start_date=start,end_date=end,results_release_time=end,is_published=False)
        db.session.add(q)
        for original in source.questions:
            item=Question(quiz=q,question_text=original.question_text,question_type=original.question_type,marks=original.marks)
            db.session.add(item)
            for o in original.options:
                db.session.add(Option(question=item,option_text=o.option_text,is_correct=o.is_correct))
        db.session.commit()
        return q

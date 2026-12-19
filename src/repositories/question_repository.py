
from database import db
from models import BankQuestion, BankOption


class QuestionRepository:

    @staticmethod
    def get_by_id(question_id):
        return db.session.get(BankQuestion, question_id)

    @staticmethod
    def get_all(instructor_id, search='', kind=''):

        query = BankQuestion.query.filter_by(
            instructor_id=instructor_id
        )

        if search:
            query = query.filter(
                BankQuestion.question_text.icontains(
                    search,
                    autoescape=True
                )
            )

        if kind in ('MCQ', 'TF'):
            query = query.filter_by(
                question_type=kind
            )

        return query.order_by(
            BankQuestion.bank_question_id.desc()
        ).all()

    @staticmethod
    def create(instructor_id, text, kind, marks,
               options, correct):

        item = BankQuestion(
            instructor_id=instructor_id,
            question_text=text,
            question_type=kind,
            marks=marks
        )

        for i, option in enumerate(options):
            item.options.append(
                BankOption(
                    option_text=option,
                    is_correct=(i == correct)
                )
            )

        db.session.add(item)
        db.session.commit()

        return item

    @staticmethod
    def update(item, text, kind, marks,
               options, correct):

        item.question_text = text
        item.question_type = kind
        item.marks = marks

        item.options.clear()

        for i, option in enumerate(options):
            item.options.append(
                BankOption(
                    option_text=option,
                    is_correct=(i == correct)
                )
            )

        db.session.commit()

        return item

    @staticmethod
    def delete(item):

        db.session.delete(item)
        db.session.commit()

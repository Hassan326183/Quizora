
from test_workflow import app
from models import User, BankQuestion, Quiz
from repositories.question_repository import QuestionRepository
from repositories.quiz_repository import QuizRepository
from decimal import Decimal


# Test 1 - Create Question

def test_create_bank_question(app):

    with app.app_context():

        instructor = User.query.filter_by(
            email='instructor@quizora.test'
        ).one()

        item = QuestionRepository.create(
            instructor.user_id,
            'What is 2 + 2?',
            'MCQ',
            Decimal('2.00'),
            ['3', '4', '5'],
            1
        )

        saved = QuestionRepository.get_by_id(
            item.bank_question_id
        )

        assert saved is not None
        assert saved.question_text == 'What is 2 + 2?'
        assert saved.marks == Decimal('2.00')
        assert saved.question_type == 'MCQ'
        assert len(saved.options) == 3

        correct = [
            option.option_text
            for option in saved.options
            if option.is_correct
        ]

        assert correct == ['4']


# Test 2 - Update Question

def test_update_bank_question(app):

    with app.app_context():

        instructor = User.query.filter_by(
            email='instructor@quizora.test'
        ).one()

        item = QuestionRepository.create(
            instructor.user_id,
            'What is 2 + 2?',
            'MCQ',
            Decimal('2.00'),
            ['3', '4', '5'],
            1
        )

        QuestionRepository.update(
            item,
            'What is 5 + 5?',
            'MCQ',
            Decimal('3.00'),
            ['8', '10', '12'],
            1
        )

        saved = QuestionRepository.get_by_id(
            item.bank_question_id
        )

        assert saved.question_text == 'What is 5 + 5?'
        assert saved.marks == Decimal('3.00')
        assert len(saved.options) == 3

        correct = [
            option.option_text
            for option in saved.options
            if option.is_correct
        ]

        assert correct == ['10']


# Test 3 - Delete Question

def test_delete_bank_question(app):

    with app.app_context():

        instructor = User.query.filter_by(
            email='instructor@quizora.test'
        ).one()

        item = QuestionRepository.create(
            instructor.user_id,
            'What is 2 + 2?',
            'MCQ',
            Decimal('2.00'),
            ['3', '4', '5'],
            1
        )

        bid = item.bank_question_id

        QuestionRepository.delete(item)

        assert QuestionRepository.get_by_id(bid) is None


# Test 4 - Assign Question to Quiz

def test_assign_bank_question(app):

    with app.app_context():

        instructor = User.query.filter_by(
            email='instructor@quizora.test'
        ).one()

        item = QuestionRepository.create(
            instructor.user_id,
            'What is 2 + 2?',
            'MCQ',
            Decimal('2.00'),
            ['3', '4', '5'],
            1
        )

        quiz = Quiz.query.filter_by(
            title='Unpublished Draft Quiz'
        ).one()

        before = len(quiz.questions)

        assigned = QuizRepository.assign_question(
            quiz,
            item
        )

        assert len(quiz.questions) == before + 1
        assert assigned.question_text == item.question_text
        assert assigned.marks == item.marks
        assert assigned.question_type == item.question_type
        assert len(assigned.options) == len(item.options)

        correct = [
            option.option_text
            for option in assigned.options
            if option.is_correct
        ]

        assert correct == ['4']

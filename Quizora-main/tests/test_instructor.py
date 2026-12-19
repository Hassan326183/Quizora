
from test_workflow import app, login, post
from models import User, Quiz, BankQuestion
from repositories.question_repository import QuestionRepository
from decimal import Decimal


# Test 1 - FR-26 Search and Filter

def test_question_bank_search_filter(app):

    c = app.test_client()
    login(c, 'instructor@quizora.test')

    with app.app_context():

        instructor = User.query.filter_by(
            email='instructor@quizora.test'
        ).one()

        QuestionRepository.create(
            instructor.user_id,
            'Python is a programming language',
            'TF',
            Decimal('1.00'),
            ['True', 'False'],
            0
        )

        QuestionRepository.create(
            instructor.user_id,
            'What is 2 + 2?',
            'MCQ',
            Decimal('2.00'),
            ['3', '4', '5'],
            1
        )

    response = c.get(
        '/instructor/question-bank?search=python&kind=TF'
    )

    assert response.status_code == 200
    assert b'Python is a programming language' in response.data
    assert b'What is 2 + 2?' not in response.data


# Test 2 - FR-23 Performance Report

def test_quiz_performance(app):

    c = app.test_client()
    login(c, 'instructor@quizora.test')

    with app.app_context():

        quiz = Quiz.query.filter_by(
            title='Database Systems Quiz'
        ).one()

        qid = quiz.quiz_id

    response = c.get(
        f'/instructor/quiz/{qid}/performance'
    )

    assert response.status_code == 200
    assert b'Database Systems Quiz' in response.data

    export = c.get(
        f'/instructor/quiz/{qid}/performance/export'
    )

    assert export.status_code == 200
    assert export.mimetype == 'text/csv'
    assert b'Student ID' in export.data
    assert b'Percentage' in export.data


# Test 3 - Instructor Permissions

def test_instructor_permissions(app):

    c = app.test_client()
    login(c, 'student@quizora.test')

    with app.app_context():

        quiz = Quiz.query.filter_by(
            title='Database Systems Quiz'
        ).one()

        qid = quiz.quiz_id

    assert c.get(
        '/instructor/question-bank'
    ).status_code == 403

    assert c.get(
        '/instructor/question-bank/new'
    ).status_code == 403

    assert c.get(
        f'/instructor/quiz/{qid}/performance'
    ).status_code == 403

    assert c.get(
        f'/instructor/quiz/{qid}/performance/export'
    ).status_code == 403


# Test 4 - Invalid Question Validation

def test_invalid_bank_question(app):

    c = app.test_client()
    login(c, 'instructor@quizora.test')

    with app.app_context():
        before = BankQuestion.query.count()

    response = post(
        c,
        '/instructor/question-bank/new',
        {
            'text': 'Invalid question',
            'kind': 'MCQ',
            'marks': '-5',
            'options': 'A\nB\nC',
            'correct': '1'
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b'Invalid question details' in response.data

    with app.app_context():
        assert BankQuestion.query.count() == before

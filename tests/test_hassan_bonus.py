from test_workflow import app, login, post
from app import create_app
from repositories.user_repository import UserRepository
from strategies.grading_strategy import get_strategy
from types import SimpleNamespace
import pytest

def test_named_testing_config():
    a = create_app('testing')
    assert a.testing
    assert a.config['SQLALCHEMY_DATABASE_URI'] == 'sqlite:///:memory:'

def test_invalid_config():
    with pytest.raises(ValueError):
        create_app('unknown')

def test_user_repository(app):
    with app.app_context():
        user = UserRepository.by_email('student@quizora.test')
        assert UserRepository.get(user.user_id) == user
        assert UserRepository.by_email('missing@example.com') is None

@pytest.mark.parametrize('kind', ['MCQ', 'TF'])
def test_grading_strategy(kind):
    q = SimpleNamespace(question_id=1)
    strategy = get_strategy(kind)
    assert strategy.is_correct(q, SimpleNamespace(selected_option=SimpleNamespace(question_id=1, is_correct=True)))
    assert not strategy.is_correct(q, SimpleNamespace(selected_option=SimpleNamespace(question_id=1, is_correct=False)))
    assert not strategy.is_correct(q, None)
    assert not strategy.is_correct(q, SimpleNamespace(selected_option=SimpleNamespace(question_id=2, is_correct=True)))

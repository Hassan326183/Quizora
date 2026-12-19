from test_workflow import app, post
from create_admin import save_admin
from models import User
import pytest

def test_admin_create_and_reset(app):
    with app.app_context():
        assert save_admin('admin@quizora.test', 'FirstPass123')
        assert not save_admin('admin@quizora.test', 'SecondPass123')
        assert User.query.filter_by(email='admin@quizora.test').count() == 1
    c = app.test_client()
    c.get('/login')
    assert b'Invalid email' in post(c, '/login', {'email':'admin@quizora.test','password':'FirstPass123'}).data
    assert post(c, '/login', {'email':'admin@quizora.test','password':'SecondPass123'}, follow_redirects=True).status_code == 200
    assert c.get('/admin/users/').status_code == 200

def test_admin_setup_does_not_promote_student(app):
    with app.app_context():
        with pytest.raises(ValueError):
            save_admin('student@quizora.test', 'NewPassword123')
        assert User.query.filter_by(email='student@quizora.test').one().role == 'Student'

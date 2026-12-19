from test_workflow import app, login, post
from models import Quiz, Attempt, User, Notification
from database import db
from werkzeug.security import generate_password_hash


def test_fr27_history(app):
    c=app.test_client(); login(c)
    assert b'No completed quizzes' in c.get('/student/history').data
    with app.app_context(): qid=Quiz.query.filter_by(title='Database Systems Quiz').one().quiz_id
    post(c,f'/student/quiz/{qid}/start')
    with app.app_context(): aid=Attempt.query.one().attempt_id
    post(c,f'/student/attempt/{aid}/submit')
    assert b'Database Systems Quiz' in c.get('/student/history').data
    other=app.test_client(); login(other,'other@quizora.test')
    assert b'Database Systems Quiz' not in other.get('/student/history').data


def test_fr28_duplicate(app):
    c=app.test_client(); login(c,'instructor@quizora.test')
    with app.app_context():
        q=Quiz.query.filter_by(title='Database Systems Quiz').one(); qid=q.quiz_id; count=len(q.questions)
    assert post(c,f'/instructor/quiz/{qid}/duplicate').status_code==302
    with app.app_context():
        copy=Quiz.query.filter_by(title='Copy of Database Systems Quiz').one()
        assert not copy.is_published and len(copy.questions)==count and not copy.attempts
        assert all(q.options for q in copy.questions)


def test_fr29_export(app):
    c=app.test_client(); login(c)
    with app.app_context(): qid=Quiz.query.filter_by(title='Database Systems Quiz').one().quiz_id
    post(c,f'/student/quiz/{qid}/start')
    with app.app_context(): aid=Attempt.query.one().attempt_id
    post(c,f'/student/attempt/{aid}/submit')
    assert b'Database Systems Quiz' in c.get('/student/history/export').data
    other=app.test_client(); login(other,'other@quizora.test')
    assert b'Database Systems Quiz' not in other.get('/student/history/export').data


def test_fr30_read_all(app):
    with app.app_context():
        p=User(name='Parent',email='evolution-parent@example.com',role='Parent',password=generate_password_hash('password123'))
        db.session.add(p); db.session.flush(); uid=p.user_id
        db.session.add(Notification(user_id=uid,message='Example',status='unread')); db.session.commit()
    c=app.test_client(); login(c,'evolution-parent@example.com')
    assert post(c,'/parent/notifications/read-all').status_code==302
    with app.app_context(): assert Notification.query.filter_by(user_id=uid).one().status=='read'

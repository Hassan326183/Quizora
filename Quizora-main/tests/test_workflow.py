import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'deployment'))
from app import create_app
from seed_dev import seed
from models import Quiz, Attempt, Result, utc_now
from database import db
from datetime import timedelta
import pytest
@pytest.fixture
def app():
    a=create_app({'TESTING':True,'SQLALCHEMY_DATABASE_URI':'sqlite:///:memory:','SECRET_KEY':'test'})
    with a.app_context(): seed()
    return a

def post(c,url,data=None,**kw):
    with c.session_transaction() as s: token=s['csrf']
    return c.post(url,data=data,headers={'X-CSRF-Token':token},**kw)
def login(c,email='student@quizora.test'):
    c.get('/login'); return post(c,'/login',{'email':email,'password':'password123'},follow_redirects=True)
def test_student_flow(app):
    c=app.test_client(); assert login(c).status_code==200
    with app.app_context():
        q=Quiz.query.filter_by(title='Database Systems Quiz').one(); qid=q.quiz_id; choices={x.question_id:next(o.option_id for o in x.options if o.is_correct) for x in q.questions}
    assert b'Unpublished Draft Quiz' not in c.get('/student/').data
    assert post(c,f'/student/quiz/{qid}/start').status_code==302
    with app.app_context(): aid=Attempt.query.one().attempt_id
    assert c.get(f'/student/attempt/{aid}').status_code==200
    for q,o in choices.items(): assert post(c,f'/student/attempt/{aid}/save',json={'question_id':q,'option_id':o}).status_code==200
    assert post(c,f'/student/attempt/{aid}/submit').status_code==302
    assert post(c,f'/student/attempt/{aid}/submit').status_code==302
    with app.app_context(): assert Result.query.one().percentage==100
    assert c.get(f'/student/attempt/{aid}/result').status_code==200

def test_invalid_and_role(app):
    c=app.test_client(); c.get('/login'); assert b'Invalid email' in post(c,'/login',{'email':'x','password':'x'}).data
    login(c); assert c.get('/instructor/').status_code==403

def test_expiry(app):
    c=app.test_client(); login(c)
    with app.app_context(): qid=Quiz.query.filter_by(title='Database Systems Quiz').one().quiz_id
    post(c,f'/student/quiz/{qid}/start')
    with app.app_context():
        a=Attempt.query.one(); aid=a.attempt_id; a.started_at=utc_now()-timedelta(hours=2); db.session.commit()
    assert c.get(f'/student/attempt/{aid}').status_code==302
    with app.app_context(): assert Result.query.one().score==0

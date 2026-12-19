from test_workflow import app, login, post
from models import User
from database import db
from werkzeug.security import generate_password_hash
import pytest

@pytest.mark.parametrize('role', ['Student','Parent','Instructor'])
def test_registration_approval(app, role):
    c=app.test_client(); c.get('/register')
    email='pending@example.com'
    assert post(c,'/register',dict(name='Pending',email=email,password='password123',role=role)).status_code==302
    with app.app_context():
        user=User.query.filter_by(email=email).one(); uid=user.user_id
        assert user.approval_status=='pending'
        db.session.add(User(name='Admin',email='approval-admin@example.com',role='Admin',password=generate_password_hash('password123'))); db.session.commit()
    assert b'pending admin approval' in login(c,email).data
    with c.session_transaction() as s: assert 'uid' not in s
    admin=app.test_client(); login(admin,'approval-admin@example.com')
    assert post(admin,f'/admin/users/{uid}/approval',{'status':'approved'}).status_code==302
    login(c,email)
    with c.session_transaction() as s: assert s['uid']==uid
    assert post(admin,f'/admin/users/{uid}/approval',{'status':'rejected'}).status_code==302
    assert c.get('/account').status_code==302
    assert b'account has been rejected' in login(c,email).data

def test_non_admin_cannot_approve(app):
    c=app.test_client(); login(c)
    assert post(c,'/admin/users/1/approval',{'status':'approved'}).status_code==403

def test_public_admin_registration_blocked(app):
    c=app.test_client(); c.get('/register')
    post(c,'/register',dict(name='Fake',email='fake@example.com',password='password123',role='Admin'))
    with app.app_context(): assert User.query.filter_by(email='fake@example.com').first() is None

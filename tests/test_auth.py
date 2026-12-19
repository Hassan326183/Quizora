from test_workflow import app, login, post
from models import User
from database import db
from werkzeug.security import generate_password_hash, check_password_hash

def test_profile(app):
    c=app.test_client(); login(c)
    assert post(c,'/account/profile',{'name':'Updated','email':'updated@example.com','current_password':'password123'}).status_code==302
    with app.app_context(): assert User.query.filter_by(email='updated@example.com').one().name=='Updated'

def test_password_change(app):
    c=app.test_client(); login(c)
    assert post(c,'/account/password',{'current_password':'password123','password':'newpassword123','confirm_password':'newpassword123'}).status_code==302
    with app.app_context(): assert check_password_hash(User.query.filter_by(email='student@quizora.test').one().password,'newpassword123')

def test_admin_permission(app):
    c=app.test_client(); login(c)
    assert c.get('/admin/users/').status_code==403
    assert post(c,'/admin/users/create',{}).status_code==403

def test_admin_create(app):
    with app.app_context():
        db.session.add(User(name='Admin',email='admin@example.com',role='Admin',password=generate_password_hash('password123'))); db.session.commit()
    c=app.test_client(); login(c,'admin@example.com')
    assert post(c,'/admin/users/create',{'name':'New','email':'new@example.com','role':'Instructor','password':'password123'}).status_code==302
    with app.app_context(): assert User.query.filter_by(email='new@example.com').one().role=='Instructor'

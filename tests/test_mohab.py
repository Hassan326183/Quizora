from test_workflow import app, login, post
from database import db
from models import User, ParentLink, Notification
from werkzeug.security import generate_password_hash

def client(app, role):
    with app.app_context():
        u=User(name=role,email=role.lower()+'-m@example.com',role=role,password=generate_password_hash('password123'))
        db.session.add(u); db.session.commit(); uid=u.user_id
    c=app.test_client(); assert login(c,role.lower()+'-m@example.com').status_code==200
    return c,uid

def test_parent_link(app):
    a,_=client(app,'Admin'); p,pid=client(app,'Parent')
    with app.app_context(): sid=User.query.filter_by(role='Student').first().user_id
    assert post(a,'/admin/parents',{'parent_id':pid,'student_id':sid}).status_code==302
    with app.app_context(): assert ParentLink.query.filter_by(parent_id=pid,student_id=sid).count()==1
    assert p.get('/parent/').status_code==200

def test_parent_permissions(app):
    p,_=client(app,'Parent'); assert p.get('/admin/parents').status_code==403
    assert p.get('/student/regrades').status_code==403

def test_notification_read(app):
    p,pid=client(app,'Parent')
    with app.app_context():
        n=Notification(user_id=pid,message='Test',status='unread'); db.session.add(n); db.session.commit(); nid=n.notification_id
    assert post(p,f'/parent/notifications/{nid}/read').status_code==302
    with app.app_context(): assert db.session.get(Notification,nid).status=='read'

def test_regrade_foreign_result(app):
    c=app.test_client(); login(c)
    assert post(c,'/student/regrades',{'result_id':999,'reason':'Review'}).status_code==403

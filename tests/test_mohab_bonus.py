from test_mohab import app, client, post
from database import db
from models import Notification, User
from repositories.family_repository import FamilyRepository as Repo

def test_repository_roles(app):
    with app.app_context(): assert all(u.role=='Student' for u in Repo.users('Student'))

def test_notification_isolation(app):
    p,pid=client(app,'Parent')
    with app.app_context():
        uid=User.query.filter_by(role='Student').first().user_id
        n=Notification(user_id=uid,message='Private',status='unread'); Repo.add(n); Repo.commit(); nid=n.notification_id
    assert post(p,f'/parent/notifications/{nid}/read').status_code==403
    assert b'Private' not in p.get('/parent/notifications').data

def test_empty_requests(app):
    with app.app_context(): assert Repo.requests([])==[]

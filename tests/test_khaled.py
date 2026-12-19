from test_workflow import app, login, post
from database import db
from models import User, Course, Enrollment
from werkzeug.security import generate_password_hash


def admin_client(app):
    with app.app_context():
        db.session.add(User(name='Admin', email='kadmin@example.com', role='Admin', password=generate_password_hash('password123')))
        db.session.commit()
    c = app.test_client()
    login(c, 'kadmin@example.com')
    return c


def create_course(app, c):
    with app.app_context():
        iid = User.query.filter_by(role='Instructor').first().user_id
    assert post(c, '/admin/courses/save', {'name':'New course', 'instructor_id':iid}).status_code == 302
    with app.app_context():
        return Course.query.filter_by(course_name='New course').one().course_id, iid


def test_course_crud(app):
    c = admin_client(app)
    assert c.get('/admin/courses').status_code == 200
    cid, iid = create_course(app, c)
    post(c, '/admin/courses/save', {'course_id':cid, 'name':'Updated course', 'instructor_id':iid})
    with app.app_context():
        assert db.session.get(Course, cid).course_name == 'Updated course'
    post(c, f'/admin/courses/{cid}/delete')
    with app.app_context():
        assert db.session.get(Course, cid) is None


def test_enroll_withdraw(app):
    c = admin_client(app)
    cid, _ = create_course(app, c)
    with app.app_context():
        uid = User.query.filter_by(role='Student').first().user_id
    data = {'student_id':uid, 'course_id':cid}
    post(c, '/admin/enrollments/add', data)
    post(c, '/admin/enrollments/add', data)
    with app.app_context():
        eid = Enrollment.query.filter_by(user_id=uid, course_id=cid).one().enrollment_id
    assert c.get('/admin/enrollments').status_code == 200
    post(c, f'/admin/courses/{cid}/delete')
    with app.app_context():
        assert db.session.get(Course, cid) is not None
    post(c, f'/admin/enrollments/{eid}/withdraw')
    with app.app_context():
        assert db.session.get(Enrollment, eid) is None


def test_system_reports(app):
    c = admin_client(app)
    response = c.get('/admin/reports')
    assert response.status_code == 200
    assert b'Course performance' in response.data
    assert b'Submitted attempts' in response.data


def test_academic_admin_permissions(app):
    c = app.test_client()
    login(c)
    for path in ('courses', 'enrollments', 'reports'):
        assert c.get('/admin/' + path).status_code == 403
    assert post(c, '/admin/courses/save', {}).status_code == 403
    assert post(c, '/admin/enrollments/add', {}).status_code == 403

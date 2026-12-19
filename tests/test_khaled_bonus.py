from test_workflow import app, post
from test_khaled import admin_client, create_course
from repositories.course_repository import CourseRepository
from repositories.enrollment_repository import EnrollmentRepository
from repositories.academic_report_repository import AcademicReportRepository


def test_course_repository(app):
    c = admin_client(app)
    cid, iid = create_course(app, c)
    with app.app_context():
        assert CourseRepository.get(cid).course_name == 'New course'
        assert CourseRepository.user(iid).role == 'Instructor'
        assert CourseRepository.delete(cid)
        assert CourseRepository.get(cid) is None


def test_enrollment_repository(app):
    c = admin_client(app)
    cid, _ = create_course(app, c)
    with app.app_context():
        uid = CourseRepository.users('Student')[0].user_id
        assert not EnrollmentRepository.exists(uid, cid)
        EnrollmentRepository.add(uid, cid)
        assert EnrollmentRepository.exists(uid, cid)
        assert not CourseRepository.delete(cid)
        eid = next(e.enrollment_id for e, u, course in EnrollmentRepository.all() if e.user_id == uid and e.course_id == cid)
        EnrollmentRepository.withdraw(eid)
        assert not EnrollmentRepository.exists(uid, cid)


def test_report_repository(app):
    c = admin_client(app)
    create_course(app, c)
    with app.app_context():
        counts, totals, rows = AcademicReportRepository.summary()
        assert counts['Admin'] >= 1
        assert totals['Courses'] == len(rows)
        assert any(row[0] == 'New course' for row in rows)


def test_invalid_course_and_enrollment(app):
    c = admin_client(app)
    assert post(c, '/admin/courses/save', {'name': ''}).status_code == 302
    assert post(c, '/admin/enrollments/add', {}).status_code == 302
    with app.app_context():
        assert all(course.course_name for course in CourseRepository.all())

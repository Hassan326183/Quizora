from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from repositories.course_repository import CourseRepository
from repositories.enrollment_repository import EnrollmentRepository
from repositories.academic_report_repository import AcademicReportRepository
from controllers.auth import role_required

bp = Blueprint('admin_academics', __name__, url_prefix='/admin')

@bp.route('/courses')
@role_required('Admin')
def courses():
    return render_template('admin_courses.html', courses=CourseRepository.all(), instructors=CourseRepository.users('Instructor'))

@bp.post('/courses/save')
@role_required('Admin')
def save_course():
    cid = request.form.get('course_id', type=int)
    name = request.form.get('name', '').strip()
    instructor = CourseRepository.user(request.form.get('instructor_id', type=int))
    if not name or len(name) > 100 or not instructor or instructor.role != 'Instructor':
        flash('Enter a valid course name and instructor.', 'danger')
    else:
        CourseRepository.save(cid, name, request.form.get('description', '').strip(), instructor.user_id)
        flash('Course saved.', 'success')
    return redirect(url_for('admin_academics.courses'))

@bp.post('/courses/<int:cid>/delete')
@role_required('Admin')
def delete_course(cid):
    if not CourseRepository.delete(cid):
        flash('Remove enrollments and resolve existing quizzes before deleting this course.', 'danger')
    else:
        flash('Course deleted.', 'success')
    return redirect(url_for('admin_academics.courses'))

@bp.get('/enrollments')
@role_required('Admin')
def enrollments():
    rows = EnrollmentRepository.all()
    return render_template('admin_enrollments.html', rows=rows, students=CourseRepository.users('Student'), courses=CourseRepository.all())

@bp.post('/enrollments/add')
@role_required('Admin')
def enroll():
    uid = request.form.get('student_id', type=int)
    cid = request.form.get('course_id', type=int)
    student = CourseRepository.user(uid)
    course = CourseRepository.get(cid)
    if not student or student.role != 'Student' or not course:
        flash('Select a valid student and course.', 'danger')
    elif EnrollmentRepository.exists(uid, cid):
        flash('Student is already enrolled.', 'warning')
    else:
        EnrollmentRepository.add(uid, cid)
        flash('Student enrolled.', 'success')
    return redirect(url_for('admin_academics.enrollments'))

@bp.post('/enrollments/<int:eid>/withdraw')
@role_required('Admin')
def withdraw(eid):
    EnrollmentRepository.withdraw(eid)
    flash('Student withdrawn. Existing results are retained.', 'success')
    return redirect(url_for('admin_academics.enrollments'))

@bp.get('/reports')
@role_required('Admin')
def reports():
    counts, totals, rows = AcademicReportRepository.summary()
    return render_template('admin_reports.html', counts=counts, totals=totals, rows=rows)

from flask import Blueprint, render_template, request, redirect, url_for, flash, g, abort, current_app
from werkzeug.security import generate_password_hash
from itsdangerous import URLSafeTimedSerializer
from hashlib import sha256
from database import db
from models import User, Course, Enrollment, ParentLink, Attempt, BankQuestion
from controllers.auth import role_required

bp = Blueprint('admin', __name__, url_prefix='/admin/users')
ROLES = ('Admin', 'Instructor', 'Student', 'Parent')

@bp.get('/')
@role_required('Admin')
def dashboard():
    return render_template('admin_users.html', users=User.query.order_by(User.name).all(), roles=ROLES)

@bp.post('/create')
@role_required('Admin')
def create():
    name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower()
    role=request.form.get('role'); password=request.form.get('password','')
    if not name or len(name)>100 or '@' not in email or len(email)>150 or role not in ROLES or len(password)<8 or User.query.filter_by(email=email).first():
        flash('Invalid or duplicate account information.', 'danger')
    else:
        db.session.add(User(name=name,email=email,role=role,password=generate_password_hash(password)))
        db.session.commit(); flash('Account created.', 'success')
    return redirect(url_for('admin.dashboard'))

@bp.post('/<int:uid>/edit')
@role_required('Admin')
def edit(uid):
    user=db.get_or_404(User,uid)
    name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower(); role=request.form.get('role')
    existing=User.query.filter_by(email=email).first()
    if not name or len(name)>100 or '@' not in email or len(email)>150 or role not in ROLES or (existing and existing.user_id!=uid):
        flash('Invalid or duplicate account information.', 'danger')
    elif role != user.role and (uid == g.user.user_id or Course.query.filter_by(instructor_id=uid).first() or Enrollment.query.filter_by(user_id=uid).first() or ParentLink.query.filter((ParentLink.parent_id==uid)|(ParentLink.student_id==uid)).first() or Attempt.query.filter_by(student_id=uid).first() or BankQuestion.query.filter_by(instructor_id=uid).first()):
        # Preserve role-specific records until a coordinated migration is available.
        flash('Role change requires review of existing role-specific records.', 'danger')
    else:
        user.name,user.email,user.role=name,email,role
        db.session.commit(); flash('Account updated.', 'success')
    return redirect(url_for('admin.dashboard'))

@bp.post('/<int:uid>/reset')
@role_required('Admin')
def issue_reset(uid):
    user=db.get_or_404(User,uid)
    token=URLSafeTimedSerializer(current_app.secret_key,salt='password-reset').dumps({'uid':uid,'version':sha256(user.password.encode()).hexdigest()})
    response=current_app.make_response(render_template('admin_reset.html', token=token))
    response.headers['Cache-Control']='no-store'
    return response

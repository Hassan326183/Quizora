from flask import Blueprint, render_template, request, redirect, url_for, flash, g, abort, current_app
from werkzeug.security import generate_password_hash
from itsdangerous import URLSafeTimedSerializer
from hashlib import sha256
from repositories.user_repository import UserRepository
from controllers.auth import role_required

bp = Blueprint('admin', __name__, url_prefix='/admin/users')
ROLES = ('Admin', 'Instructor', 'Student', 'Parent')

@bp.get('/overview')
@role_required('Admin')
def overview():
    users = UserRepository.all()
    counts = {role: sum(u.role == role for u in users) for role in ROLES}
    statuses = {status: sum(u.approval_status == status for u in users) for status in ('approved', 'pending', 'rejected')}
    return render_template('admin_dashboard.html', counts=counts, statuses=statuses, total=len(users), pending=[u for u in users if u.approval_status == 'pending'])

@bp.get('/')
@role_required('Admin')
def dashboard():
    return render_template('admin_users.html', users=UserRepository.all(), roles=ROLES)

@bp.post('/create')
@role_required('Admin')
def create():
    name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower()
    role=request.form.get('role'); password=request.form.get('password','')
    if not name or len(name)>100 or '@' not in email or len(email)>150 or role not in ROLES or len(password)<8 or UserRepository.by_email(email):
        flash('Invalid or duplicate account information.', 'danger')
    else:
        UserRepository.create(name=name,email=email,role=role,password=generate_password_hash(password))
        flash('Account created.', 'success')
    return redirect(url_for('admin.dashboard'))

@bp.post('/<int:uid>/edit')
@role_required('Admin')
def edit(uid):
    user=UserRepository.get_or_404(uid)
    name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower(); role=request.form.get('role')
    existing=UserRepository.by_email(email)
    if not name or len(name)>100 or '@' not in email or len(email)>150 or role not in ROLES or (existing and existing.user_id!=uid):
        flash('Invalid or duplicate account information.', 'danger')
    elif role != user.role and (uid == g.user.user_id or user.approval_status != 'approved' or UserRepository.has_role_records(uid)):
        # Preserve role-specific records until a coordinated migration is available.
        flash('Role change requires review of existing role-specific records.', 'danger')
    else:
        user.name,user.email,user.role=name,email,role
        UserRepository.save(); flash('Account updated.', 'success')
    return redirect(url_for('admin.dashboard'))

@bp.post('/<int:uid>/reset')
@role_required('Admin')
def issue_reset(uid):
    user=UserRepository.get_or_404(uid)
    token=URLSafeTimedSerializer(current_app.secret_key,salt='password-reset').dumps({'uid':uid,'version':sha256(user.password.encode()).hexdigest()})
    response=current_app.make_response(render_template('admin_reset.html', token=token))
    response.headers['Cache-Control']='no-store'
    return response


@bp.post('/<int:uid>/approval')
@role_required('Admin')
def approval(uid):
    user = UserRepository.get_or_404(uid)
    status = request.form.get('status')
    if user.role == 'Admin' or status not in ('approved', 'rejected'):
        abort(400)
    user.approval_status = status
    UserRepository.save()
    flash('Account approval status updated.', 'success')
    return redirect(url_for('admin.dashboard'))

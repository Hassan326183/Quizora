from flask import Blueprint, request, render_template, redirect, url_for, session, g, abort, flash
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from database import db
from models import User
bp = Blueprint('auth', __name__)
def role_required(role):
    def decorate(fn):
        @wraps(fn)
        def wrapped(*a, **kw):
            if not g.user: return redirect(url_for('auth.login'))
            if g.user.role != role: abort(403)
            return fn(*a, **kw)
        return wrapped
    return decorate
@bp.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form.get('email','').strip().lower()).first()
        if user and check_password_hash(user.password, request.form.get('password','')):
            session.clear(); session['uid'] = user.user_id
            return redirect(url_for('home'))
        flash('Invalid email or password.', 'danger')
    return render_template('auth.html', register=False)
@bp.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower(); password=request.form.get('password',''); role=request.form.get('role')
        if not name or len(name)>100 or '@' not in email or len(email)>150 or len(password)<8 or role not in ('Student','Parent') or User.query.filter_by(email=email).first():
            flash('Invalid or duplicate account information. Use at least eight password characters.', 'danger')
        else:
            db.session.add(User(name=name,email=email,password=generate_password_hash(password),role=role)); db.session.commit()
            return redirect(url_for('auth.login'))
    return render_template('auth.html', register=True)
@bp.post('/logout')
def logout():
    session.clear(); return redirect(url_for('auth.login'))
@bp.get('/account')
def account():
    if not g.user: return redirect(url_for('auth.login'))
    return render_template('account.html')

@bp.post('/account/profile')
def update_profile():
    if not g.user: return redirect(url_for('auth.login'))
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip().lower()
    existing = User.query.filter_by(email=email).first()
    if not name or len(name)>100 or '@' not in email or len(email)>150 or (existing and existing.user_id != g.user.user_id):
        flash('Invalid or duplicate profile information.', 'danger')
    elif not check_password_hash(g.user.password, request.form.get('current_password','')):
        flash('Incorrect current password.', 'danger')
    else:
        g.user.name, g.user.email = name, email
        db.session.commit()
        flash('Profile updated.', 'success')
    return redirect(url_for('auth.account'))

@bp.post('/account/password')
def change_password():
    if not g.user: return redirect(url_for('auth.login'))
    password = request.form.get('password','')
    if not check_password_hash(g.user.password, request.form.get('current_password','')):
        flash('Incorrect current password.', 'danger')
    elif len(password)<8 or password != request.form.get('confirm_password'):
        flash('Passwords must match and contain at least eight characters.', 'danger')
    else:
        g.user.password = generate_password_hash(password)
        db.session.commit()
        session.clear()
        return redirect(url_for('auth.login'))
    return redirect(url_for('auth.account'))

@bp.route('/reset-password', methods=['GET','POST'])
def reset_password():
    from flask import current_app
    from itsdangerous import URLSafeTimedSerializer, BadData
    from hashlib import sha256
    import hmac
    serializer = URLSafeTimedSerializer(current_app.secret_key, salt='password-reset')
    if request.method == 'POST':
        try:
            data = serializer.loads(request.form.get('token',''), max_age=1800)
            user = db.session.get(User, data['uid'])
            if not user or not hmac.compare_digest(data['version'], sha256(user.password.encode()).hexdigest()):
                raise ValueError()
            password = request.form.get('password','')
            if len(password)<8 or password != request.form.get('confirm_password'):
                flash('Passwords must match and contain at least eight characters.', 'danger')
            else:
                user.password = generate_password_hash(password)
                db.session.commit(); session.clear()
                return redirect(url_for('auth.login'))
        except (BadData, ValueError, KeyError, TypeError):
            flash('Invalid or expired reset token.', 'danger')
    return render_template('reset_password.html')

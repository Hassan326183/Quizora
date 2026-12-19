from flask import Flask, redirect, url_for, session, request, abort, g
from database import db
from config import Config
from models import User
import secrets

def create_app(config=None):
    app = Flask(__name__, template_folder="views")
    app.config.from_object(Config)
    if config: app.config.update(config)
    db.init_app(app)
    from controllers.auth import bp as auth
    from controllers.instructor import bp as instructor
    from controllers.attempt import bp as attempt
    from controllers.admin import bp as admin
    for bp in (auth, instructor, attempt, admin): app.register_blueprint(bp)
    @app.before_request
    def security():
        g.user = db.session.get(User, session.get('uid')) if session.get('uid') else None
        if request.method == 'POST' and not secrets.compare_digest(session.get('csrf','missing'), request.form.get('csrf_token') or request.headers.get('X-CSRF-Token') or ''): abort(400)
    @app.context_processor
    def context():
        if 'csrf' not in session: session['csrf'] = secrets.token_hex(32)
        return dict(user=g.user, csrf_token=session['csrf'])
    @app.route('/')
    def home():
        if not g.user: return redirect(url_for('auth.login'))
        if g.user.role == 'Student': return redirect(url_for('attempt.dashboard'))
        if g.user.role == 'Instructor': return redirect(url_for('instructor.dashboard'))
        if g.user.role == "Admin": return redirect(url_for("admin.dashboard"))
        return 'Dashboard scheduled for final phase. <a href="/account">Account</a>'
    @app.cli.command('expire-attempts')
    def expire_attempts():
        from models import Attempt, grade
        for attempt in Attempt.query.filter_by(status='in_progress').all():
            if attempt.is_expired(): grade(attempt)
    with app.app_context(): db.create_all()
    return app

if __name__ == '__main__': create_app().run()

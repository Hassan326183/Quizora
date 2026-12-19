from flask import Flask, redirect, url_for, session, request, abort, g
from database import db
from config import CONFIGS
try:
    from repositories.user_repository import UserRepository
except ModuleNotFoundError as exc:
    if exc.name != "repositories.user_repository":
        raise
    UserRepository = None
import os
from models import User
import secrets

def create_app(config_name=None, *, config=None):
    # Keep compatibility with existing tests and deployment callers.
    if isinstance(config_name, dict):
        config, config_name = config_name, None
    name = config_name or os.getenv("QUIZORA_CONFIG", "development")
    if name not in CONFIGS: raise ValueError("Unknown configuration: " + name)
    app = Flask(__name__, template_folder="views")
    app.config.from_object(CONFIGS[name])
    if name == "production" and not os.getenv("SECRET_KEY") and not (config or {}).get("SECRET_KEY"):
        raise ValueError("Production requires SECRET_KEY")
    if config: app.config.update(config)
    db.init_app(app)
    from controllers.auth import bp as auth
    from controllers.instructor import bp as instructor
    from controllers.attempt import bp as attempt
    from controllers.admin import bp as admin
    from controllers.family import bp as family
    for bp in (auth, instructor, attempt, admin, family):
        app.register_blueprint(bp)
    try:
        from controllers.admin_academics import bp as academics
    except ModuleNotFoundError as exc:
        if exc.name != "controllers.admin_academics":
            raise
    else:
        app.register_blueprint(academics)
    @app.before_request
    def security():
        uid = session.get('uid')
        g.user = (UserRepository.get(uid) if UserRepository else db.session.get(User, uid)) if uid else None
        if request.method == 'POST':
            token = session.get('csrf')
            supplied = request.form.get('csrf_token') or request.headers.get('X-CSRF-Token') or ''
            if not token or not secrets.compare_digest(token, supplied):
                abort(400)
    @app.context_processor
    def context():
        if 'csrf' not in session: session['csrf'] = secrets.token_hex(32)
        return dict(user=g.user, csrf_token=session['csrf'], registered_blueprints=app.blueprints)
    @app.route('/')
    def home():
        if not g.user: return redirect(url_for('auth.login'))
        if g.user.role == 'Student': return redirect(url_for('attempt.dashboard'))
        if g.user.role == 'Instructor': return redirect(url_for('instructor.dashboard'))
        if g.user.role == "Admin": return redirect(url_for("admin.dashboard"))
        if g.user.role == 'Parent': return redirect(url_for('family.dashboard'))
        return 'Dashboard scheduled for final phase. <a href="/account">Account</a>'
    @app.cli.command('expire-attempts')
    def expire_attempts():
        from models import Attempt, grade
        for attempt in Attempt.query.filter_by(status='in_progress').all():
            if attempt.is_expired(): grade(attempt)
    with app.app_context(): db.create_all()
    return app

if __name__ == '__main__': create_app().run()

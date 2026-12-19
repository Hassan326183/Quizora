import sys
from pathlib import Path
from getpass import getpass
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from app import create_app
from database import db
from models import User
from werkzeug.security import generate_password_hash

def save_admin(email, password):
    email = email.strip().lower()
    if '@' not in email or len(email)>150 or len(password)<8:
        raise ValueError('Invalid email or password (minimum eight characters).')
    user = User.query.filter_by(email=email).first()
    if user and user.role != 'Admin':
        raise ValueError('Email belongs to a non-admin account.')
    created = user is None
    if created:
        user = User(name='Administrator', email=email, role='Admin')
        db.session.add(user)
    user.password = generate_password_hash(password)
    db.session.commit()
    return created

if __name__ == '__main__':
    email = input('Admin email: ')
    password = getpass('Password: ')
    with create_app().app_context():
        try:
            created = save_admin(email, password)
        except ValueError as exc:
            raise SystemExit(str(exc))
        print('Admin account created.' if created else 'Admin password updated.')
        print('Database:', db.engine.url.database)

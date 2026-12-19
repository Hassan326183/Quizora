import sys
from pathlib import Path
from getpass import getpass
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from app import create_app
from database import db
from models import User
from werkzeug.security import generate_password_hash

if __name__ == '__main__':
    email=input('Admin email: ').strip().lower()
    password=getpass('Password: ')
    if '@' not in email or len(email)>150 or len(password)<8: raise SystemExit('Invalid credentials')
    with create_app().app_context():
        if User.query.filter_by(email=email).first(): raise SystemExit('Email already exists')
        db.session.add(User(name='Administrator',email=email,role='Admin',password=generate_password_hash(password)))
        db.session.commit()

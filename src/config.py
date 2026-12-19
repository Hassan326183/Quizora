import os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///' + str(ROOT / 'dev_quizora.db'))
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.getenv('SECRET_KEY') or os.urandom(32)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

class DevelopmentConfig(Config):
    DEBUG = False

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SECRET_KEY = 'testing-only-key'

class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True

CONFIGS = {'development': DevelopmentConfig, 'testing': TestingConfig, 'production': ProductionConfig}

"""Run alongside the web server to finalize disconnected attempts."""
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from app import create_app
from models import Attempt, grade
from database import db
app = create_app()
while True:
    with app.app_context():
        for attempt in Attempt.query.filter_by(status='in_progress').all():
            if attempt.is_expired():
                try:
                    grade(attempt)
                except Exception:
                    db.session.rollback()
                    app.logger.exception('Timeout finalization failed')
    time.sleep(2)

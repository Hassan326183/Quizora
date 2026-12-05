# Quizora — Team 99 / Phase 4
Flask MVC prototype. Python 3.10+ recommended. From the repository root:

```sh
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python deployment/seed_dev.py
python app.py
```
Open http://127.0.0.1:5001. Demo password for all seeded users: `password123`.
- student@quizora.test (enrolled)
- other@quizora.test (not enrolled)
- instructor@quizora.test (owns demo course)

Instructor: create a quiz, set UTC dates and duration, save draft, add questions, then publish. Student: log in, open quiz, answer, refresh to verify autosave, submit and view results when released. Seed quiz intentionally releases immediately for demonstration. New quizzes release no earlier than closing. Registration supports students and parents; enrollment is seeded, not self-service.

Run `python -m pytest -q`. The environment used to prepare this archive lacked Flask and could not install it; tests are supplied but not executed. Python compilation and SQL schema parsing were checked. Use a fresh database; `python deployment/seed_dev.py --reset` deletes local demo data. Default SQLite is a prototype deviation from Phase 3 MySQL. Set SECRET_KEY in the shell for stable sessions; do not use demo credentials in production. DATABASE_URL optionally configures the app; seed script intentionally uses local demo SQLite only. For disconnected timeout handling, run `python deployment/timeout_worker.py` in a second terminal using the same environment. It checks every two seconds. Concurrent submissions and worker operation require local testing. The modern interface uses local HTML, CSS and JavaScript without Bootstrap. No migration of old databases included.

See docs/Phase_4_Report.pdf for traceability and outstanding checks. GitHub work must be performed by actual team members; retain branches and export main after merges.

## Windows / PyCharm
Double-click `run_windows.bat` (also starts the timeout worker; close its window when finished) or select the project `.venv/Scripts/python.exe` interpreter in PyCharm. The MVC directories are `src/models`, `src/views`, and `src/controllers`. Grading is implemented in the model.

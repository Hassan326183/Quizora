# Quizora - Team 99

## About the Project

Quizora is an online quiz system developed for Phase 4 of our Software Engineering project. Instructors can create quizzes, and students can take them and receive their grades automatically.

## Technologies Used

- Python and Flask
- HTML, CSS and JavaScript
- SQLite
- MVC Architecture

## How to Run

Open the project in PyCharm and run the following commands in the terminal:

```sh
python -m pip install -r requirements.txt
python deployment/seed_dev.py
python app.py
```

Open http://127.0.0.1:5001 in your browser.

For automatic submission, open another terminal and run:

```sh
python deployment/timeout_worker.py
```

## Test Accounts

| Role | Email |
|---|---|
| Student | student@quizora.test |
| Instructor | instructor@quizora.test |
| Unenrolled Student | other@quizora.test |

Password for all accounts: `password123`

## Implemented Features

- User registration and login
- Login validation and logout
- Creating and editing quizzes
- Quiz scheduling and publishing
- Setting quiz duration
- Multiple-choice and true/false questions
- Viewing available quizzes
- Taking quizzes
- Automatically saving answers
- Manual and automatic submission
- Automatic grading
- Saving grades
- Viewing results and feedback

## Project Structure

- `src/models` - Database models and grading
- `src/views` - HTML pages
- `src/controllers` - Application logic
- `src/static` - CSS and JavaScript
- `deployment` - Database setup and timeout worker
- `docs` - Phase 4 report
- `tests` - Project tests

## Testing

To run the tests:

```sh
python -m pytest -q
```

## Notes

This version uses SQLite instead of MySQL for the prototype. Course enrollment is currently added through the seed file. Some features will be completed in the final phase.

The tests are included but still need to be run and verified.

## Team Members

- Hassan Ismaeel
- Youssef Ahmed Hany
- Khaled Kassem
- Mohab Tamer

## Phase 4 Progress

13 out of 25 functional requirements are targeted in this phase (52%).

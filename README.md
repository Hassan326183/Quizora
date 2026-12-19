# Quizora - Team 99 / Phase 5

## About the Project

Quizora is an online quiz system developed for our Software Engineering project. The system allows instructors to create and manage quizzes, while students can take quizzes and receive their grades automatically.

Phase 5 extends the instructor functionality with a reusable Question Bank, quiz performance reports, CSV export, and improved software architecture using Repository and Adapter patterns.

## Team Members

- Hassan Ismaeel
- Youssef Ahmed Hany
- Khaled Kassem
- Mohab Tamer

## Technologies Used

- Python
- Flask
- Flask-SQLAlchemy
- HTML
- CSS
- JavaScript
- SQLite
- Pytest
- MVC Architecture
- Repository Pattern
- Adapter Pattern

## How to Run the Project

Open the project in PyCharm or VS Code and write the following commands in the terminal:

Create a virtual environment:

```sh
python -m venv .venv
```

Activate it:

```sh
.venv\Scripts\activate
```

Install the requirements:

```sh
python -m pip install -r requirements.txt
```

Set up the database:

```sh
python deployment/seed_dev.py
```

Run the application:

```sh
python app.py
```

Open the website:

http://127.0.0.1:5001

For automatic quiz submission, open another terminal and run:

```sh
python deployment/timeout_worker.py
```

## Test Accounts

| Role | Email | Password |
|---|---|---|
| Student | student@quizora.test | password123 |
| Instructor | instructor@quizora.test | password123 |
| Unenrolled Student | other@quizora.test | password123 |

These accounts are for local development and testing only.

## Functional Requirements

| FR | Description | Team Member |
|---|---|---|
| FR01 | Registration, login and logout | Hassan |
| FR02 | Login validation | Hassan |
| FR09 | Create and manage quizzes | Youssef |
| FR10 | Schedule and publish quizzes | Youssef |
| FR11 | Set quiz duration | Youssef |
| FR12 | Create and manage reusable questions in the Question Bank | Youssef |
| FR13 | Assign Question Bank questions to quizzes | Youssef |
| FR14 | Add questions, correct answers and marks | Youssef |
| FR15 | View available quizzes and details | Khaled |
| FR16 | Start and take quizzes | Khaled |
| FR17 | Automatically save answers | Khaled |
| FR18 | Manual and automatic submission | Mohab |
| FR19 | Automatic grading | Hassan |
| FR20 | Save student grades | Hassan |
| FR21 | View results and feedback | Mohab |
| FR23 | View quiz performance reports | Youssef |
| FR26 | Export quiz performance reports to CSV | Youssef |

## GitHub Branches


### Hassan Phase 5 draft
Account profile editing, password change, administrator-assisted password reset and admin user creation/editing are added. Create the first administrator with `python deployment/create_admin.py`. Role changes involving existing academic records are restricted to avoid corrupting data. Account deletion/deactivation is not included.

Docker: `docker build -t quizora .` then `docker run --rm -p 5001:5001 -e SECRET_KEY=your-long-random-secret -v quizora-data:/data quizora`. Create an administrator using `docker exec -it CONTAINER_ID python deployment/create_admin.py`. Run the existing timeout worker separately against the same database for disconnected attempts. Use HTTPS at the deployment proxy in production.

Tests: `python -m pytest -v` (install requirements first). CI runs tests and builds and smoke-tests the Docker image. No new passing test or coverage result is claimed until executed.

# Quizora - Team 99 / Phase 4

## About the Project

Quizora is an online quiz system developed for our Software Engineering project. The system allows instructors to create and manage quizzes, while students can take quizzes and receive their grades automatically.

## Team Members

- Hassan Ismaeel
- Youssef Ahmed Hany
- Khaled Kassem
- Mohab Tamer

## Technologies Used

- Python
- Flask
- HTML
- CSS
- JavaScript
- SQLite
- MVC Architecture

## How to Run the Project

Open the project in PyCharm and write the following commands in the terminal:

```sh
python -m venv .venv
```

Activate the virtual environment:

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

Run the project:

```sh
python app.py
```

Open the website at http://127.0.0.1:5001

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

## Functional Requirements

| FR | Description | Team Member |
|---|---|---|
| FR01 | Registration, login and logout | Hassan |
| FR02 | Login validation | Hassan |
| FR09 | Create and manage quizzes | Youssef |
| FR10 | Schedule and publish quizzes | Youssef |
| FR11 | Set quiz duration | Youssef |
| FR14 | Add questions, correct answers and marks | Youssef |
| FR15 | View available quizzes and details | Khaled |
| FR16 | Start and take quizzes | Khaled |
| FR17 | Automatically save answers | Khaled |
| FR18 | Manual and automatic submission | Mohab |
| FR19 | Automatic grading | Hassan |
| FR20 | Save student grades | Hassan |
| FR21 | View results and feedback | Mohab |

## GitHub Branches

- `main`
- `hassan/auth-grading`
- `youssef/instructor`
- `khaled/student-quiz`
- `mohab/submission-results`

## MVC Architecture

The project follows the MVC architecture:

- Model: Handles the database, users, quizzes, answers and grading.
- View: Displays the website pages using HTML and CSS.
- Controller: Handles user requests and connects the models with the views.

## Project Structure

```text
Quizora/
├── src/
│   ├── models/
│   ├── views/
│   ├── controllers/
│   ├── static/
│   │   ├── css/
│   │   └── js/
│   ├── app.py
│   ├── config.py
│   └── database.py
├── deployment/
│   ├── schema.sql
│   ├── seed_dev.py
│   └── timeout_worker.py
├── docs/
│   └── Phase_4_Report.pdf
├── tests/
│   └── test_workflow.py
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Instructor Features

- Create and edit quizzes.
- Set quiz duration and dates using UTC.
- Add multiple-choice and true/false questions.
- Set correct answers and marks.
- Publish quizzes.

## Student Features

- Register and log in.
- View available quizzes.
- Start and answer quizzes.
- Save answers automatically.
- Submit quizzes manually or automatically when the time ends.
- View grades and feedback after results are released.

## Testing

To run the project tests:

```sh
python -m pytest -q
```

The tests are included but still need to be executed and verified.

## Notes

- SQLite is used instead of MySQL in the current prototype.
- Course enrollment is currently managed through the seed file.
- The timeout worker must be running to handle expired attempts when students disconnect.
- The provided accounts are for testing only.
- The remaining requirements will be completed in the final phase.

## Phase 4 Progress

- Total functional requirements: 25
- Phase 4 functional requirements: 13
- Target completion: 52%

More details about the requirements can be found in `docs/Phase_4_Report.pdf`.

# Quizora – Team 99 / Phase 5

## About the Project

Quizora is an online quiz and automatic grading system developed for our Software Engineering course (CSAI 203).

The system allows instructors to create and manage quizzes, students to complete quizzes and receive their grades, parents to monitor academic performance, and administrators to manage the entire system.

Phase 5 extends the previous implementation with account management, course management, student enrollment, question banks, performance reports, regrade requests, parent access, notifications, and improved software architecture.

The project also includes automated testing, Docker containerization, GitHub Actions CI, and additional bonus features.

## Team Members

| Name | Student ID |
|---|---|
| Hassan Ismaeel | 202400601 |
| Youssef Ahmed Hany | 202402546 |
| Khaled Kassem | 202401626 |
| Mohab Tamer | 202401604 |

## System Roles

### Administrator

- Access a dedicated administration dashboard.
- View user and account approval statistics.
- Create and manage user accounts.
- Approve or reject registration requests.
- Manage user roles and reset passwords.
- Create, update and delete courses.
- Manage student enrollment and withdrawal.
- Manage parent-student relationships.
- View academic and system reports.
- Search and filter user accounts.

### Instructor

- Create, edit and manage quizzes.
- Schedule and publish quizzes.
- Set quiz duration and result release time.
- Create and manage reusable Question Bank questions.
- Assign questions to quizzes.
- Create multiple-choice and true/false questions.
- Set correct answers and question marks.
- View student performance reports.
- Export quiz reports to CSV.
- Review and resolve student regrade requests.

### Student

- Register and manage a personal account.
- View available quizzes.
- Start and complete timed quizzes.
- Automatically save answers.
- Submit quizzes manually or automatically when time expires.
- Receive automatically calculated grades.
- View released results and feedback.
- Submit regrade requests.

### Parent

- Register a parent account.
- View linked students.
- Monitor released academic results.
- Receive result availability notifications.
- Mark notifications as read.

## Account Approval System

Quizora includes an account approval system that allows administrators to control access to the platform.

Newly registered students, instructors and parents must receive administrator approval before signing in.

Account statuses:

- **Pending:** Waiting for administrator approval.
- **Approved:** Allowed to access the system.
- **Rejected:** Access to the system is blocked.

Administrators can approve or reject accounts through the Manage Users page.

Existing accounts and administrator-created accounts remain approved. Rejected users with active sessions are blocked on their next request.

Public registration as an administrator is not allowed.

## Admin Dashboard

The redesigned administration interface provides a professional and organized experience using a navy blue, white and slate gray color scheme.

The dashboard includes:

- Total user statistics.
- Student, instructor and parent statistics.
- Account approval statistics.
- Dedicated Manage Users page.
- User search and filtering.
- Account status indicators.
- Quick access to courses, enrollments, parent links and reports.
- Improved administration navigation.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Flask | Web application framework |
| Flask-SQLAlchemy | Database management |
| SQLite | Database storage |
| HTML | Page structure |
| CSS | User interface styling |
| JavaScript | Interactive features and quiz timer |
| Jinja2 | Dynamic HTML templates |
| Werkzeug | Password hashing |
| Pytest | Automated testing |
| Pytest-Cov | Test coverage measurement |
| Docker | Application containerization |
| Gunicorn | WSGI application server |
| GitHub Actions | Continuous integration |
| Git and GitHub | Version control and collaboration |

## Software Architecture

### MVC Architecture

Quizora follows the Model-View-Controller architecture to separate application responsibilities.

- **Model:** Database entities and application data.
- **View:** HTML templates and user interfaces.
- **Controller:** Request handling and application operations.

### Repository Pattern

The Repository Pattern separates database access from application controllers.

Repositories include:

- User Repository
- Grading Repository
- Question Repository
- Quiz Repository
- Result Repository
- Course Repository
- Enrollment Repository
- Academic Report Repository
- Family Repository

### Adapter Pattern

The CSV Adapter converts quiz performance information into a downloadable CSV format.

### Strategy Pattern

The Grading Strategy separates grading behavior according to question types.

### Application Factory

The application uses the `create_app()` factory function to initialize Flask and its components.

Three configurations are supported:

- Development
- Testing
- Production

### Flask Blueprints

The application is organized into separate modules:

- Authentication
- Administration
- Academic Administration
- Instructor
- Quiz Attempts
- Family Management

## Functional Requirements

| FR | Description | Team Member |
|---|---|---|
| FR01 | Registration, login and logout | Hassan |
| FR02 | Validate user credentials | Hassan |
| FR03 | Manage profile and password | Hassan |
| FR04 | Manage user accounts and roles | Hassan |
| FR05 | Create and manage courses | Khaled |
| FR06 | Manage student enrollment and withdrawal | Khaled |
| FR07 | Manage parent-student relationships | Mohab |
| FR08 | Generate administrative reports | Khaled |
| FR09 | Create and manage quizzes | Youssef |
| FR10 | Schedule and publish quizzes | Youssef |
| FR11 | Set quiz duration | Youssef |
| FR12 | Create and manage reusable Question Bank questions | Youssef |
| FR13 | Assign Question Bank questions to quizzes | Youssef |
| FR14 | Support MCQ and true/false questions | Youssef |
| FR15 | View available quizzes | Khaled |
| FR16 | Start and take quizzes | Khaled |
| FR17 | Automatically save answers | Khaled |
| FR18 | Manual and automatic quiz submission | Mohab |
| FR19 | Automatic grading | Hassan |
| FR20 | Calculate and store student grades | Hassan |
| FR21 | View results and feedback | Mohab |
| FR22 | Submit and manage regrade requests | Mohab |
| FR23 | View and export quiz performance reports | Youssef |
| FR24 | Allow parents to view linked student results | Mohab |
| FR25 | Provide notifications | Mohab |

### Additional Features

| Feature | Team Member |
|---|---|
| Account approval system | Hassan |
| Redesigned admin dashboard | Hassan |
| User search and filtering | Hassan |
| Account status management | Hassan |

## Team Contributions

### Hassan Ismaeel

- Authentication and credential validation.
- Profile and password management.
- Administrator account management.
- Automatic grading and grade storage.
- Account approval system.
- Admin dashboard redesign.
- Application Factory.
- User and Grading repositories.
- Strategy Pattern.
- Docker configuration.
- GitHub Actions CI.
- Automated testing.

### Youssef Ahmed Hany

- Quiz creation and management.
- Quiz scheduling and publishing.
- Quiz duration configuration.
- Question Bank management.
- Question assignment.
- Instructor performance reports.
- CSV export.
- Adapter Pattern.
- Question, Quiz and Result repositories.
- Automated testing.

### Khaled Kassem

- Available quizzes.
- Student quiz interface.
- Automatic answer saving.
- Course management.
- Enrollment and withdrawal.
- Administrative reports.
- Academic Administration Blueprint.
- Course, Enrollment and Academic Report repositories.
- Automated testing.

### Mohab Tamer

- Manual and automatic quiz submission.
- Student results and feedback.
- Parent-student relationships.
- Regrade requests.
- Parent dashboard.
- Notifications.
- Family Blueprint.
- Family Repository.
- Automated testing.

## Project Structure

```text
Quizora/
├── .github/
│   └── workflows/
│       └── ci.yml
├── deployment/
│   ├── create_admin.py
│   ├── seed_dev.py
│   ├── timeout_worker.py
│   └── schema.sql
├── docs/
├── src/
│   ├── adapters/
│   ├── controllers/
│   ├── models/
│   ├── repositories/
│   ├── strategies/
│   ├── static/
│   │   ├── css/
│   │   └── js/
│   ├── views/
│   ├── app.py
│   ├── config.py
│   └── database.py
├── tests/
├── app.py
├── Dockerfile
├── requirements.txt
└── README.md
```

## How to Run the Project

### 1. Clone the Repository

```sh
git clone https://github.com/Hassan326183/Quizora.git
cd Quizora
```

### 2. Create a Virtual Environment

```sh
python -m venv .venv
```

### 3. Activate the Virtual Environment

Windows:

```sh
.venv\Scripts\activate
```

Linux or macOS:

```sh
source .venv/bin/activate
```

### 4. Install Requirements

```sh
python -m pip install -r requirements.txt
```

### 5. Set Up the Database

```sh
python deployment/seed_dev.py
```

This command initializes the development database and creates demonstration accounts and quizzes when appropriate.

### 6. Create an Administrator Account

```sh
python deployment/create_admin.py
```

Enter the administrator email and password when requested.

The password will not appear while typing for security reasons.

### 7. Run the Application

```sh
python app.py
```

Open the website:

http://127.0.0.1:5001

### 8. Enable Automatic Quiz Submission

Open another terminal, activate the same virtual environment and run:

```sh
python deployment/timeout_worker.py
```

The worker checks expired quiz attempts and processes automatic submissions.

## Test Accounts

| Role | Email | Password |
|---|---|---|
| Student | student@quizora.test | password123 |
| Instructor | instructor@quizora.test | password123 |
| Unenrolled Student | other@quizora.test | password123 |
| Administrator | Created using create_admin.py | Selected during setup |
| Parent | Created through registration | Selected during registration |

These accounts are intended for local development and testing only.

Newly registered accounts require administrator approval.

## Database Management

Quizora uses SQLite as its default database.

The database stores:

- Users and roles.
- Account approval statuses.
- Courses and enrollments.
- Quizzes and questions.
- Question options.
- Quiz attempts and answers.
- Results and grades.
- Parent-student relationships.
- Regrade requests.
- Notifications.

The application supports the `DATABASE_URL` environment variable for database configuration.

Existing SQLite databases are updated with the account approval column during application startup.

Back up existing databases before upgrading.

## Security Features

- Password hashing.
- Credential validation.
- Role-based access control.
- Account approval and rejection.
- Session-based authentication.
- CSRF protection.
- Input validation.
- Restricted access to student results.
- Restricted access to administration pages.
- Prevention of unauthorized administrator registration.
- Environment-based secret key configuration.

## Automated Testing

Quizora uses Pytest to verify application functionality.

The test suite covers areas including:

- Authentication.
- Account approval.
- Administrator operations.
- Quiz management.
- Question Bank.
- Quiz attempts and submission.
- Automatic grading.
- Repository operations.
- CSV export.
- Course and enrollment management.
- Parent functionality.
- Regrade requests.
- Notifications.

Run the tests:

```sh
python -m pytest tests -v
```

## Test Coverage

Install the coverage package:

```sh
python -m pip install pytest-cov
```

Run tests with coverage:

```sh
python -m pytest tests -v --cov=src --cov-report=term-missing
```

Generate an HTML coverage report:

```sh
python -m pytest tests --cov=src --cov-report=html
```

Open `htmlcov/index.html` to view the coverage report.

The Phase 5 bonus coverage target is at least 80% for controllers and repositories.

## Docker

Quizora supports Docker containerization.

### Build the Docker Image

```sh
docker build -t quizora .
```

### Run the Docker Container

```sh
docker run -d --name quizora -p 5001:5001 -e SECRET_KEY=local-test-secret quizora
```

Open:

http://127.0.0.1:5001

### View Container Logs

```sh
docker logs quizora
```

### Stop and Remove the Container

```sh
docker stop quizora
docker rm quizora
```

Use a persistent database volume and a secure secret key for deployments that need to retain data.

## GitHub Actions – Continuous Integration

The project includes an automated CI workflow located at:

`.github/workflows/ci.yml`

The workflow runs automatically on pushes and pull requests.

CI performs the following operations:

1. Checks out the repository.
2. Configures Python 3.12.
3. Installs project dependencies.
4. Runs automated tests.
5. Generates test coverage information.
6. Builds the Docker image.
7. Starts the Docker container.
8. Verifies that the login page responds successfully.
9. Displays Docker logs and cleans up the container.

## GitHub Branches and Collaboration

The team uses Git branches and pull requests to organize development.

Branch naming conventions:

| Branch | Purpose |
|---|---|
| `main` | Integrated project |
| `phase5/hassan4` | Hassan's Phase 5 implementation |
| `phase5/mohab` | Mohab's Phase 5 implementation |
| `bonus/hassan` | Hassan's bonus implementation |
| `bonus/account-approval` | Account approval system |
| `bonus/admin-dashboard` | Admin dashboard redesign |

Additional member branches are used for individual development and integration.

Team members develop their assigned features separately, test their changes and submit pull requests before merging into the main branch.

## Phase 5 Bonus Features

The project includes additional architectural and functional improvements:

| Bonus Feature | Implementation |
|---|---|
| Flask Blueprints | Modular application controllers |
| Application Factory | Development, testing and production configurations |
| Repository Pattern | Dedicated database access repositories |
| Adapter Pattern | CSV report export |
| Strategy Pattern | Question grading strategies |
| Requirements Evolution | Additional account approval functionality |
| Additional Unit Tests | Extended feature and repository testing |
| Test Coverage | Automated coverage measurement |
| Admin Dashboard | Improved administration interface |

## Non-Functional Requirements

The project addresses the following quality attributes:

- **Security:** Authentication, authorization and password protection.
- **Usability:** Organized interfaces and role-specific dashboards.
- **Maintainability:** MVC, repositories, blueprints and design patterns.
- **Reliability:** Automatic answer saving and submission.
- **Data Integrity:** Database relationships and input validation.
- **Testability:** Automated tests and separate testing configuration.
- **Portability:** Docker-based application deployment.

Automated tests and coverage reports provide evidence for applicable quality requirements.

## Troubleshooting

### Missing Python Packages

```sh
python -m pip install -r requirements.txt
```

### Duplicate Test Collection Errors

Make sure there is no additional `Quizora-main` project folder inside the repository.

Run tests using:

```sh
python -m pytest tests -v
```

### Administrator Login Issues

Run the administrator setup script again:

```sh
python deployment/create_admin.py
```

Make sure the application and setup script use the same database.

### Account Pending Approval

Sign in as an administrator, open Manage Users and approve the account.

### Automatic Submission Not Working

Make sure the timeout worker is running:

```sh
python deployment/timeout_worker.py
```

## Repository

https://github.com/Hassan326183/Quizora

## Academic Information

- **Course:** Software Engineering – CSAI 203
- **Team:** 99
- **Project:** Quizora
- **Phase:** 5

Developed by Team 99 as part of the Software Engineering course.

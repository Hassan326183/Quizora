-- SQLite prototype schema; ORM is authoritative.
PRAGMA foreign_keys=ON;
CREATE TABLE user(user_id INTEGER PRIMARY KEY,name VARCHAR(100) NOT NULL,email VARCHAR(150) NOT NULL UNIQUE,password VARCHAR(255) NOT NULL,role VARCHAR(30) NOT NULL,approval_status VARCHAR(20) NOT NULL DEFAULT 'approved');
CREATE TABLE course(course_id INTEGER PRIMARY KEY,instructor_id INTEGER REFERENCES user(user_id),course_name VARCHAR(100) NOT NULL,description TEXT);
CREATE TABLE enrollment(enrollment_id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES user(user_id),course_id INTEGER NOT NULL REFERENCES course(course_id));
CREATE TABLE parent_link(link_id INTEGER PRIMARY KEY,parent_id INTEGER NOT NULL REFERENCES user(user_id),student_id INTEGER NOT NULL REFERENCES user(user_id));
CREATE TABLE quiz(quiz_id INTEGER PRIMARY KEY,course_id INTEGER NOT NULL REFERENCES course(course_id),title VARCHAR(150) NOT NULL,duration INTEGER NOT NULL,start_date DATETIME NOT NULL,end_date DATETIME NOT NULL,is_published BOOLEAN NOT NULL DEFAULT 0,results_release_time DATETIME);
CREATE TABLE question(question_id INTEGER PRIMARY KEY,quiz_id INTEGER NOT NULL REFERENCES quiz(quiz_id),question_text TEXT NOT NULL,marks NUMERIC(5,2) NOT NULL,question_type VARCHAR(20) NOT NULL DEFAULT 'MCQ');
CREATE TABLE question_option(option_id INTEGER PRIMARY KEY,question_id INTEGER NOT NULL REFERENCES question(question_id),option_text VARCHAR(255) NOT NULL,is_correct BOOLEAN NOT NULL DEFAULT 0);
CREATE TABLE attempt(attempt_id INTEGER PRIMARY KEY,student_id INTEGER NOT NULL REFERENCES user(user_id),quiz_id INTEGER NOT NULL REFERENCES quiz(quiz_id),status VARCHAR(30) NOT NULL DEFAULT 'in_progress',started_at DATETIME NOT NULL,submitted_at DATETIME,UNIQUE(student_id,quiz_id));
CREATE TABLE answer(answer_id INTEGER PRIMARY KEY,attempt_id INTEGER NOT NULL REFERENCES attempt(attempt_id),question_id INTEGER NOT NULL REFERENCES question(question_id),selected_option_id INTEGER REFERENCES question_option(option_id),is_correct BOOLEAN NOT NULL DEFAULT 0,UNIQUE(attempt_id,question_id));
CREATE TABLE result(result_id INTEGER PRIMARY KEY,attempt_id INTEGER NOT NULL UNIQUE REFERENCES attempt(attempt_id),score NUMERIC(6,2) NOT NULL,total_marks NUMERIC(6,2) NOT NULL,percentage NUMERIC(5,2) NOT NULL DEFAULT 0);
CREATE TABLE regrade_request(request_id INTEGER PRIMARY KEY,result_id INTEGER NOT NULL REFERENCES result(result_id),reason TEXT NOT NULL,status VARCHAR(30) NOT NULL);
CREATE TABLE notification(notification_id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES user(user_id),message TEXT NOT NULL,status VARCHAR(30) NOT NULL);
-- PHASE 5 YOUSSEF: Question Bank

CREATE TABLE IF NOT EXISTS bank_question (
    bank_question_id INTEGER PRIMARY KEY,
    instructor_id INTEGER NOT NULL,
    question_text TEXT NOT NULL,
    marks NUMERIC(5, 2) NOT NULL,
    question_type VARCHAR(20) NOT NULL DEFAULT 'MCQ',

    FOREIGN KEY (instructor_id)
        REFERENCES user(user_id)
);

CREATE TABLE IF NOT EXISTS bank_option (
    bank_option_id INTEGER PRIMARY KEY,
    bank_question_id INTEGER NOT NULL,
    option_text VARCHAR(255) NOT NULL,
    is_correct BOOLEAN NOT NULL DEFAULT FALSE,

    FOREIGN KEY (bank_question_id)
        REFERENCES bank_question(bank_question_id)
);
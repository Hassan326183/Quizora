# Quizora — Design V2

Class diagram (focused on changed components; controller modules represented as components).

```mermaid
classDiagram
class UserRepository
class AttemptRepository {
  +history(uid)
  +find(uid,qid)
  +start(uid,qid)
  +save_answer(aid,qid,oid)
}
class QuizRepository {
  +duplicate(source)
}
class FamilyRepository
class User {
  user_id
  approval_status
}
class Quiz
class Question
class Option
class Attempt
class Answer
class Result
class Notification
class AdminController
class AttemptController
class InstructorController
class FamilyController
AdminController ..> UserRepository
AttemptController ..> AttemptRepository
InstructorController ..> QuizRepository
FamilyController ..> FamilyRepository
UserRepository ..> User
AttemptRepository ..> Attempt
QuizRepository ..> Quiz
FamilyRepository ..> Notification
User "1" -- "*" Attempt
Quiz "1" -- "*" Attempt
Quiz "1" -- "*" Question
Question "1" -- "*" Option
Attempt "1" -- "*" Answer
Attempt "1" -- "0..1" Result
User "1" -- "*" Notification
```

## Sequence — Duplicate quiz

```mermaid
sequenceDiagram
actor Instructor
participant UI as Instructor dashboard
participant C as instructor.duplicate
participant R as QuizRepository
participant DB as Database
Instructor->>UI: Duplicate quiz
UI->>C: POST with CSRF token
C->>R: get_by_id(qid)
R->>DB: Retrieve source
DB-->>R: Quiz
R-->>C: Source quiz
alt Owns quiz
 C->>R: duplicate(source)
 R->>DB: Insert draft, questions and options; commit
 DB-->>R: Saved draft
 R-->>C: New quiz
 C-->>UI: Redirect to editor
else Not owner
 C-->>UI: 403 Forbidden
end
```

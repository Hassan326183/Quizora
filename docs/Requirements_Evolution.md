# Quizora — Team 99 — Requirements evolution V2

Proposed numbering assumes the original SRS ends at FR25. The existing question-bank search/filter feature is also labelled FR26 in source; reconcile that numbering with the instructor before submission. This is an addendum, not a replacement for the original SRS.

| ID | Requirement | Acceptance criterion |
|---|---|---|
| FR26 | Admin account approval | Self-registered users cannot sign in until approved; rejected users cannot sign in. Existing implementation retained. |
| FR27 | Student quiz history | Student sees their own submitted attempts, including past courses; unreleased grades remain hidden. |
| FR28 | Duplicate quiz | Owning instructor can copy questions, options and marks into an unpublished draft without copying attempts. Draft starts tomorrow UTC and retains original window length. |
| FR29 | Download personal results | Student downloads CSV of only their own released results. |
| FR30 | Read all notifications | Parent can mark their own existing notifications read in one action. |

## UC26 — Approve account
Actor: Administrator. Preconditions: authenticated administrator and pending non-admin account. Trigger: select Approve in Manage Users. Main flow: system checks role and CSRF token, retrieves account, sets approved status, commits and displays confirmation. Alternative: administrator rejects account; invalid status is rejected; unauthorized requests are denied. Postcondition: approved user may sign in, rejected user may not.

## UC28 — Duplicate quiz
Actor: Instructor. Preconditions: authenticated instructor owns a quiz. Trigger: select Duplicate quiz on dashboard. Main flow: system verifies ownership and CSRF, copies quiz settings, questions and options, creates unpublished draft with new dates, commits, opens editor. Alternative: missing quiz returns 404; another instructor's quiz returns 403. Postcondition: independent draft exists; original and attempts are unchanged.

## Traceability
FR26: tests/test_approval.py; FR27–FR30: tests/test_evolution.py. Tests are supplied but execution is pending.

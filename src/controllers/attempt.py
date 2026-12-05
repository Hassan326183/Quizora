from flask import (
    Blueprint, request, render_template,
    redirect, url_for, g, abort, jsonify
)

from database import db

from models import (
    Quiz, Enrollment, Attempt,
    Answer, Option, utc_now
)

from .auth import role_required
from sqlalchemy.exc import IntegrityError


bp = Blueprint(
    'attempt',
    __name__,
    url_prefix='/student'
)


def eligible(q):

    enrollment = Enrollment.query.filter_by(
        user_id=g.user.user_id,
        course_id=q.course_id
    ).first()

    return enrollment is not None


def get_quiz(qid):

    q = db.get_or_404(Quiz, qid)

    if not eligible(q) or not q.is_published:
        abort(404)

    return q


def get_attempt(aid):

    a = db.get_or_404(Attempt, aid)

    if a.student_id != g.user.user_id:
        abort(403)

    return a


def active(q):

    return (
        q.is_published
        and q.start_date <= utc_now() < q.end_date
        and bool(q.questions)
    )


def state(q, a):

    if a and a.is_submitted():
        return 'attempted'

    if a and a.is_expired():
        return 'expired'

    if active(q):
        return 'open'

    return 'not_open'


@bp.get('/')
@role_required('Student')
def dashboard():

    entries = []

    quizzes = Quiz.query.filter_by(
        is_published=True
    ).all()

    for q in quizzes:

        if not eligible(q):
            continue

        a = Attempt.query.filter_by(
            student_id=g.user.user_id,
            quiz_id=q.quiz_id
        ).first()

        if active(q) or a:

            entries.append(
                dict(
                    quiz=q,
                    state=state(q, a),
                    attempt=a
                )
            )

    available_count = sum(
        e['state'] == 'open'
        for e in entries
    )

    completed_count = sum(
        e['state'] == 'attempted'
        for e in entries
    )

    return render_template(
        'student/dashboard.html',
        entries=entries,
        available_count=available_count,
        completed_count=completed_count
    )


@bp.get('/quiz/<int:quiz_id>')
@role_required('Student')
def details(quiz_id):

    q = get_quiz(quiz_id)

    a = Attempt.query.filter_by(
        student_id=g.user.user_id,
        quiz_id=quiz_id
    ).first()

    question_count = len(q.questions)

    total_marks = sum(
        x.marks for x in q.questions
    )

    return render_template(
        'student/quiz_details.html',
        quiz=q,
        question_count=question_count,
        total_marks=total_marks,
        state=state(q, a),
        in_progress_attempt=a
    )


@bp.post('/quiz/<int:quiz_id>/start')
@role_required('Student')
def start(quiz_id):

    q = get_quiz(quiz_id)

    a = Attempt.query.filter_by(
        student_id=g.user.user_id,
        quiz_id=quiz_id
    ).first()

    if not active(q):
        abort(409, 'Quiz is not available.')

    if not a:

        a = Attempt(
            student_id=g.user.user_id,
            quiz_id=quiz_id
        )

        db.session.add(a)

        try:
            db.session.commit()

        except IntegrityError:

            db.session.rollback()

            a = Attempt.query.filter_by(
                student_id=g.user.user_id,
                quiz_id=quiz_id
            ).first()

            if not a:
                abort(409)

    if a.is_submitted() or a.is_expired():

        return redirect(
            url_for('attempt.details', quiz_id=quiz_id)
        )

    return redirect(
        url_for(
            'attempt.take',
            attempt_id=a.attempt_id
        )
    )


@bp.get('/attempt/<int:attempt_id>')
@role_required('Student')
def take(attempt_id):

    a = get_attempt(attempt_id)

    if a.is_submitted() or a.is_expired():

        return redirect(
            url_for(
                'attempt.details',
                quiz_id=a.quiz_id
            )
        )

    if not eligible(a.quiz) or not active(a.quiz):
        abort(409)

    selected = {
        x.question_id: x.selected_option_id
        for x in a.answers
    }

    return render_template(
        'student/take_quiz.html',
        quiz=a.quiz,
        attempt=a,
        questions=a.quiz.questions,
        selected=selected,
        seconds_left=a.seconds_left()
    )


def save(a, qid, oid):

    option = db.session.get(Option, oid)

    if (
        not option
        or option.question_id != qid
        or option.question.quiz_id != a.quiz_id
    ):

        abort(400)

    answer = Answer.query.filter_by(
        attempt_id=a.attempt_id,
        question_id=qid
    ).first()

    if not answer:

        answer = Answer(
            attempt_id=a.attempt_id,
            question_id=qid
        )

        db.session.add(answer)

    answer.selected_option_id = oid


@bp.post('/attempt/<int:attempt_id>/save')
@role_required('Student')
def save_answer(attempt_id):

    a = get_attempt(attempt_id)

    if (
        a.is_submitted()
        or a.is_expired()
        or not eligible(a.quiz)
        or not active(a.quiz)
    ):

        return jsonify(
            error='Attempt closed'
        ), 409

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        abort(400)

    try:

        qid = int(data['question_id'])
        oid = int(data['option_id'])

    except (KeyError, ValueError, TypeError):

        abort(400)

    save(a, qid, oid)

    try:
        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return jsonify(
            error='Please select the answer again'
        ), 409

    return jsonify(saved=True)
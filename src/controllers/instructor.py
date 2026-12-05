from flask import (
    Blueprint, request, render_template,
    redirect, url_for, g, abort, flash
)

from datetime import datetime
from decimal import Decimal, InvalidOperation

from database import db
from models import Course, Quiz, Question, Option
from .auth import role_required


bp = Blueprint(
    'instructor',
    __name__,
    url_prefix='/instructor'
)


def owned(qid):

    q = db.get_or_404(Quiz, qid)

    if q.course.instructor_id != g.user.user_id:
        abort(403)

    return q


@bp.get('/')
@role_required('Instructor')
def dashboard():

    courses = Course.query.filter_by(
        instructor_id=g.user.user_id
    ).all()

    return render_template(
        'instructor.html',
        courses=courses
    )


@bp.route('/quiz/new', methods=['GET', 'POST'])
@bp.route('/quiz/<int:qid>', methods=['GET', 'POST'])
@role_required('Instructor')
def edit(qid=None):

    q = owned(qid) if qid else None

    courses = Course.query.filter_by(
        instructor_id=g.user.user_id
    ).all()

    if request.method == 'POST':

        if q and q.attempts:
            abort(409, 'Quiz has attempts and is locked.')

        try:

            course = int(request.form['course'])

            title = request.form['title'].strip()

            duration = int(request.form['duration'])

            start = datetime.fromisoformat(
                request.form['start']
            )

            end = datetime.fromisoformat(
                request.form['end']
            )

            release = (
                datetime.fromisoformat(request.form['release'])
                if request.form.get('release')
                else end
            )

            if (
                course not in [c.course_id for c in courses]
                or not title
                or len(title) > 150
                or not 1 <= duration <= 1440
                or start >= end
                or release < end
                or any(d.tzinfo is not None
                       for d in (start, end, release))
            ):
                raise ValueError()

        except (ValueError, KeyError):

            flash(
                'Check course, title, duration and UTC dates.',
                'danger'
            )

        else:

            if not q:

                q = Quiz()

                db.session.add(q)

            q.course_id = course
            q.title = title
            q.duration = duration
            q.start_date = start
            q.end_date = end
            q.results_release_time = release

            q.is_published = (
                bool(request.form.get('published'))
                and bool(q.questions)
            )

            if request.form.get('published') and not q.questions:
                flash('Add questions before publishing.', 'danger')

            db.session.commit()

            return redirect(
                url_for('instructor.edit', qid=q.quiz_id)
            )

    return render_template(
        'quiz_edit.html',
        quiz=q,
        courses=courses
    )


@bp.post('/quiz/<int:qid>/question')
@role_required('Instructor')
def question(qid):

    q = owned(qid)

    if q.attempts or q.is_published:

        abort(409, 'Unpublish before editing questions.')

    try:

        text = request.form['text'].strip()

        kind = request.form['kind']

        marks = Decimal(request.form['marks'])

        if kind == 'TF':

            options = ['True', 'False']

        else:

            options = [
                x.strip()
                for x in request.form['options'].splitlines()
                if x.strip()
            ]

        correct = int(request.form['correct']) - 1

        if (
            not text
            or kind not in ('TF', 'MCQ')
            or not marks.is_finite()
            or not 0 < marks <= 999
            or marks != marks.quantize(Decimal('0.01'))
            or len(options) < 2
            or len(set(options)) != len(options)
            or any(len(x) > 255 for x in options)
            or not 0 <= correct < len(options)
        ):

            raise ValueError()

    except (ValueError, InvalidOperation, KeyError):

        flash(
            'Invalid question, marks or answer index.',
            'danger'
        )

    else:

        item = Question(
            quiz=q,
            question_text=text,
            marks=marks,
            question_type=kind
        )

        db.session.add(item)

        db.session.flush()

        for i, o in enumerate(options):

            option = Option(
                question_id=item.question_id,
                option_text=o,
                is_correct=(i == correct)
            )

            db.session.add(option)

        db.session.commit()

        flash('Question added successfully.')

    return redirect(
        url_for('instructor.edit', qid=qid)
    )
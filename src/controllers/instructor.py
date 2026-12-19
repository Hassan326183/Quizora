from flask import Blueprint, request, render_template, redirect, url_for, g, abort, flash, Response
from datetime import datetime
from decimal import Decimal, InvalidOperation
from repositories.question_repository import QuestionRepository
from repositories.quiz_repository import QuizRepository
from repositories.result_repository import ResultRepository
from .auth import role_required
from adapters.csv_adapter import CSVResultAdapter


bp = Blueprint('instructor', __name__, url_prefix='/instructor')


# PHASE 4 - Quiz Management

def owned(qid):
    q = QuizRepository.get_by_id(qid)
    if q is None:
        abort(404)

    if q.course.instructor_id != g.user.user_id:
        abort(403)

    return q


@bp.get('/')
@role_required('Instructor')
def dashboard():
    courses = QuizRepository.get_courses(g.user.user_id)

    return render_template(
        'instructor.html',
        courses=courses
    )


@bp.route('/quiz/new', methods=['GET', 'POST'])
@bp.route('/quiz/<int:qid>', methods=['GET', 'POST'])
@role_required('Instructor')
def edit(qid=None):
    q = owned(qid) if qid else None

    courses = QuizRepository.get_courses(g.user.user_id)

    bank_questions = QuestionRepository.get_all(g.user.user_id)

    if request.method == 'POST':

        if q and q.attempts:
            abort(409, 'Quiz has attempts and is locked.')

        try:
            course = int(request.form['course'])
            title = request.form['title'].strip()
            duration = int(request.form['duration'])
            start = datetime.fromisoformat(request.form['start'])
            end = datetime.fromisoformat(request.form['end'])

            release = (
                datetime.fromisoformat(request.form['release'])
                if request.form.get('release') else end
            )

            if (
                course not in [c.course_id for c in courses]
                or not title
                or len(title) > 150
                or not 1 <= duration <= 1440
                or start >= end
                or release < end
            ):
                raise ValueError()

        except (ValueError, KeyError):
            flash(
                'Check course, title, duration and UTC dates. '
                'Release must be after closing.',
                'danger'
            )

        else:
            q = QuizRepository.save(
                q, course, title, duration, start, end, release,
                request.form.get("published")
            )

            return redirect(
                url_for('instructor.edit', qid=q.quiz_id)
            )

    return render_template(
        'quiz_edit.html',
        quiz=q,
        courses=courses,
        bank_questions=bank_questions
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

        options = (
            ['True', 'False']
            if kind == 'TF'
            else [
                x.strip()
                for x in request.form['options'].splitlines()
                if x.strip()
            ]
        )

        correct = int(request.form['correct']) - 1

        if (
            not text
            or kind not in ('TF', 'MCQ')
            or not marks.is_finite()
            or not 0 < marks <= 999
            or len(options) < 2
            or len(set(options)) != len(options)
            or any(len(x) > 255 for x in options)
            or not 0 <= correct < len(options)
        ):
            raise ValueError()

    except (ValueError, InvalidOperation, KeyError):
        flash('Invalid question, marks or answer index.', 'danger')

    else:
        QuizRepository.add_question(q, text, kind, marks, options, correct)

    return redirect(url_for('instructor.edit', qid=qid))


# PHASE 5 Youssef - FR-12 Question Bank

def owned_bank_question(bid):
    item = QuestionRepository.get_by_id(bid)
    if item is None:
        abort(404)

    if item.instructor_id != g.user.user_id:
        abort(403)

    return item


# PHASE 5 Youssef - FR-26 Search and Filter
@bp.get('/question-bank')
@role_required('Instructor')
def question_bank():
    search = request.args.get('search', '').strip()
    kind = request.args.get('kind', '').strip()

    if kind not in ('MCQ', 'TF'):
        kind = ''

    questions = QuestionRepository.get_all(g.user.user_id, search, kind)

    return render_template(
        'question_bank.html',
        questions=questions,
        search=search,
        kind=kind
    )


def validate_bank_question(form):
    text = form['text'].strip()
    kind = form['kind']
    marks = Decimal(form['marks'])

    if kind == 'TF':
        options = ['True', 'False']

    else:
        options = [
            x.strip()
            for x in form['options'].splitlines()
            if x.strip()
        ]

    correct = int(form['correct']) - 1

    if (
        not text
        or kind not in ('MCQ', 'TF')
        or not marks.is_finite()
        or not 0 < marks <= 999
        or marks != marks.quantize(Decimal('0.01'))
        or len(options) < 2
        or len(set(options)) != len(options)
        or any(len(o) > 255 for o in options)
        or not 0 <= correct < len(options)
    ):
        raise ValueError("Invalid question details")

    return text, kind, marks, options, correct


# FR-12 - Create Question

@bp.route('/question-bank/new', methods=['GET', 'POST'])
@role_required('Instructor')
def create_bank_question():

    if request.method == 'POST':

        try:
            text, kind, marks, options, correct = (
                validate_bank_question(request.form)
            )

        except (ValueError, InvalidOperation, KeyError):
            flash('Invalid question details.', 'danger')

        else:
            QuestionRepository.create(
                g.user.user_id, text, kind, marks, options, correct
            )

            flash('Question created successfully.', 'success')

            return redirect(
                url_for('instructor.question_bank')
            )

    return render_template(
        'question_edit.html',
        question=None
    )


# FR-12 - Edit Question

@bp.route('/question-bank/<int:bid>/edit', methods=['GET', 'POST'])
@role_required('Instructor')
def edit_bank_question(bid):
    item = owned_bank_question(bid)

    if request.method == 'POST':

        try:
            text, kind, marks, options, correct = (
                validate_bank_question(request.form)
            )

        except (ValueError, InvalidOperation, KeyError):
            flash('Invalid question details.', 'danger')

        else:
            QuestionRepository.update(item, text, kind, marks, options, correct)

            flash('Question updated successfully.', 'success')

            return redirect(
                url_for('instructor.question_bank')
            )

    return render_template(
        'question_edit.html',
        question=item
    )


# FR-12 - Delete Question

@bp.post('/question-bank/<int:bid>/delete')
@role_required('Instructor')
def delete_bank_question(bid):
    item = owned_bank_question(bid)

    QuestionRepository.delete(item)

    flash('Question deleted successfully.', 'success')

    return redirect(
        url_for('instructor.question_bank')
    )


# PHASE 5 Youssef - FR-13 Assign Question

@bp.post('/quiz/<int:qid>/assign-question')
@role_required('Instructor')
def assign_bank_question(qid):
    quiz = owned(qid)

    if quiz.attempts or quiz.is_published:
        abort(409, 'Unpublish before editing questions.')

    try:
        bid = int(request.form['bank_question_id'])

    except (ValueError, KeyError):
        abort(400)

    bank_item = owned_bank_question(bid)

    QuizRepository.assign_question(quiz, bank_item)

    flash('Question assigned successfully.', 'success')

    return redirect(
        url_for('instructor.edit', qid=qid)
    )


# PHASE 5 Youssef - FR-23 Performance Reports

def get_quiz_results(qid):
    return ResultRepository.get_quiz_results(qid)


@bp.get('/quiz/<int:qid>/performance')
@role_required('Instructor')
def quiz_performance(qid):
    quiz = owned(qid)

    results = get_quiz_results(qid)

    percentages = [
        result.percentage
        for result, attempt, student in results
    ]

    count = len(results)

    average = sum(percentages) / count if count else 0
    highest = max(percentages) if count else 0
    lowest = min(percentages) if count else 0

    return render_template(
        'quiz_performance.html',
        quiz=quiz,
        results=results,
        count=count,
        average=average,
        highest=highest,
        lowest=lowest
    )


# FR-23 - Export Results as CSV

@bp.get('/quiz/<int:qid>/performance/export')
@role_required('Instructor')
def export_quiz_results(qid):
    quiz = owned(qid)

    results = get_quiz_results(qid)

    output = CSVResultAdapter.adapt(results)

    return Response(
        output,
        mimetype='text/csv',
        headers={
            'Content-Disposition':
                f'attachment; filename=quiz_{quiz.quiz_id}_results.csv',
            'Cache-Control': 'no-store'
        }
    )

@bp.post('/quiz/<int:qid>/duplicate')
@role_required('Instructor')
def duplicate(qid):
    q=QuizRepository.duplicate(owned(qid))
    flash('Draft quiz copied successfully.', 'success')
    return redirect(url_for('instructor.edit',qid=q.quiz_id))

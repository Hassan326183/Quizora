from flask import Blueprint, request, render_template, redirect, url_for, g, abort, jsonify
from repositories.attempt_repository import AttemptRepository as Repo
from models import Quiz, Enrollment, Attempt, Answer, Option, Result, utc_now, grade
from .auth import role_required
from decimal import Decimal
bp=Blueprint('attempt',__name__,url_prefix='/student')
def eligible(q): return Repo.enrolled(g.user.user_id,q.course_id)
def get_quiz(qid):
    q=Repo.require(Quiz,qid)
    if not eligible(q) or not q.is_published: abort(404)
    return q
def get_attempt(aid):
    a=Repo.require(Attempt,aid)
    if a.student_id!=g.user.user_id: abort(403)
    return a
def active(q): return q.is_published and q.start_date<=utc_now()<q.end_date and bool(q.questions)
def expire(a):
    if a and not a.is_submitted() and a.is_expired(): grade(a)
def state(q,a): return 'attempted' if a and a.is_submitted() else 'open' if active(q) else 'not_open'
@bp.get('/')
@role_required('Student')
def dashboard():
    entries=[]; results=[]
    for q in Repo.published():
        if not eligible(q): continue
        a=Repo.find(g.user.user_id,q.quiz_id); expire(a)
        if active(q) or a: entries.append(dict(quiz=q,state=state(q,a),attempt=a))
        if a and a.result and q.results_release_time and utc_now()>=q.results_release_time: results.append(a.result)
    return render_template('student/dashboard.html',entries=entries,available_count=sum(e['state']=='open' for e in entries),completed_count=sum(e['state']=='attempted' for e in entries),average_score=round(sum(r.percentage for r in results)/len(results),1) if results else 0)
@bp.get('/quiz/<int:quiz_id>')
@role_required('Student')
def details(quiz_id):
    q=get_quiz(quiz_id); a=Repo.find(g.user.user_id,quiz_id); expire(a)
    return render_template('student/quiz_details.html',quiz=q,question_count=len(q.questions),total_marks=sum(x.marks for x in q.questions),state=state(q,a),in_progress_attempt=a,not_open_reason=None)
@bp.post('/quiz/<int:quiz_id>/start')
@role_required('Student')
def start(quiz_id):
    q=get_quiz(quiz_id); a=Repo.find(g.user.user_id,quiz_id)
    if not a:
        if not active(q): abort(409)
        a=Repo.start(g.user.user_id,quiz_id)
    return redirect(url_for('attempt.take',attempt_id=a.attempt_id))
@bp.get('/attempt/<int:attempt_id>')
@role_required('Student')
def take(attempt_id):
    a=get_attempt(attempt_id); expire(a)
    if a.is_submitted(): return redirect(url_for('attempt.result',attempt_id=attempt_id))
    return render_template('student/take_quiz.html',quiz=a.quiz,attempt=a,questions=a.quiz.questions,selected={x.question_id:x.selected_option_id for x in a.answers},seconds_left=a.seconds_left())
def save(a,qid,oid):
    option=Repo.option(oid)
    if not option or option.question_id!=qid or option.question.quiz_id!=a.quiz_id: abort(400)
    Repo.save_answer(a.attempt_id,qid,oid)
@bp.post('/attempt/<int:attempt_id>/save')
@role_required('Student')
def save_answer(attempt_id):
    a=get_attempt(attempt_id); expire(a)
    if a.is_submitted(): return jsonify(error='Attempt closed'),409
    data=request.get_json(silent=True) or request.form
    try: qid=int(data['question_id']); oid=int(data['option_id'])
    except (KeyError,ValueError,TypeError): abort(400)
    save(a,qid,oid); Repo.commit(); return jsonify(saved=True)
@bp.post('/attempt/<int:attempt_id>/submit')
@role_required('Student')
def submit(attempt_id):
    a=get_attempt(attempt_id); expire(a)
    if not a.is_submitted():
        for q in a.quiz.questions:
            if request.form.get(f'q_{q.question_id}'):
                try: oid=int(request.form[f'q_{q.question_id}'])
                except ValueError: abort(400)
                save(a,q.question_id,oid)
        Repo.refresh_answers(a); grade(a)
    return redirect(url_for('attempt.result',attempt_id=attempt_id))
@bp.get('/attempt/<int:attempt_id>/result')
@role_required('Student')
def result(attempt_id):
    a=get_attempt(attempt_id); expire(a)
    if not a.result: abort(409)
    if not a.quiz.results_release_time or utc_now()<a.quiz.results_release_time: return render_template('pending.html',quiz=a.quiz)
    answers={x.question_id:x for x in a.answers}; review=[]
    for q in a.quiz.questions:
        x=answers.get(q.question_id); review.append(dict(question_text=q.question_text,selected_text=x.selected_option.option_text if x and x.selected_option else None,correct_text=', '.join(o.option_text for o in q.options if o.is_correct),is_correct=bool(x and x.is_correct)))
    return render_template('student/result.html',quiz=a.quiz,result=a.result,correct_count=sum(x['is_correct'] for x in review),wrong_count=sum(bool(x['selected_text']) and not x['is_correct'] for x in review),unanswered_count=sum(not x['selected_text'] for x in review),show_answers=True,review=review,release_time=a.quiz.results_release_time)


def history_rows():
    rows = Repo.history(g.user.user_id)
    for a in rows: expire(a)
    return [a for a in rows if a.is_submitted()]

@bp.get('/history')
@role_required('Student')
def history():
    return render_template('student/history.html', rows=history_rows(), now=utc_now())

@bp.get('/history/export')
@role_required('Student')
def export_history():
    import csv, io
    from flask import Response
    output=io.StringIO()
    writer=csv.writer(output)
    writer.writerow(['Quiz','Score','Total','Percentage'])
    for a in history_rows():
        if a.result and a.quiz.results_release_time and a.quiz.results_release_time <= utc_now():
            title=a.quiz.title
            if title.lstrip().startswith(('=', '+', '-', '@')): title="'"+title
            writer.writerow([title,a.result.score,a.result.total_marks,a.result.percentage])
    return Response(output.getvalue(),mimetype='text/csv',headers={'Content-Disposition':'attachment; filename=my_results.csv','Cache-Control':'no-store'})

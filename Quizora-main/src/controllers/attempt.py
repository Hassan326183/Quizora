from flask import Blueprint, request, render_template, redirect, url_for, g, abort, jsonify
from database import db
from models import Quiz, Enrollment, Attempt, Answer, Option, Result, utc_now, grade
from .auth import role_required
from decimal import Decimal
bp=Blueprint('attempt',__name__,url_prefix='/student')
def eligible(q): return Enrollment.query.filter_by(user_id=g.user.user_id,course_id=q.course_id).first() is not None
def get_quiz(qid):
    q=db.get_or_404(Quiz,qid)
    if not eligible(q) or not q.is_published: abort(404)
    return q
def get_attempt(aid):
    a=db.get_or_404(Attempt,aid)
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
    for q in Quiz.query.filter_by(is_published=True).all():
        if not eligible(q): continue
        a=Attempt.query.filter_by(student_id=g.user.user_id,quiz_id=q.quiz_id).first(); expire(a)
        if active(q) or a: entries.append(dict(quiz=q,state=state(q,a),attempt=a))
        if a and a.result and q.results_release_time and utc_now()>=q.results_release_time: results.append(a.result)
    return render_template('student/dashboard.html',entries=entries,available_count=sum(e['state']=='open' for e in entries),completed_count=sum(e['state']=='attempted' for e in entries),average_score=round(sum(r.percentage for r in results)/len(results),1) if results else 0)
@bp.get('/quiz/<int:quiz_id>')
@role_required('Student')
def details(quiz_id):
    q=get_quiz(quiz_id); a=Attempt.query.filter_by(student_id=g.user.user_id,quiz_id=quiz_id).first(); expire(a)
    return render_template('student/quiz_details.html',quiz=q,question_count=len(q.questions),total_marks=sum(x.marks for x in q.questions),state=state(q,a),in_progress_attempt=a,not_open_reason=None)
@bp.post('/quiz/<int:quiz_id>/start')
@role_required('Student')
def start(quiz_id):
    q=get_quiz(quiz_id); a=Attempt.query.filter_by(student_id=g.user.user_id,quiz_id=quiz_id).first()
    if not a:
        if not active(q): abort(409)
        a=Attempt(student_id=g.user.user_id,quiz_id=quiz_id); db.session.add(a); db.session.commit()
    return redirect(url_for('attempt.take',attempt_id=a.attempt_id))
@bp.get('/attempt/<int:attempt_id>')
@role_required('Student')
def take(attempt_id):
    a=get_attempt(attempt_id); expire(a)
    if a.is_submitted(): return redirect(url_for('attempt.result',attempt_id=attempt_id))
    return render_template('student/take_quiz.html',quiz=a.quiz,attempt=a,questions=a.quiz.questions,selected={x.question_id:x.selected_option_id for x in a.answers},seconds_left=a.seconds_left())
def save(a,qid,oid):
    option=db.session.get(Option,oid)
    if not option or option.question_id!=qid or option.question.quiz_id!=a.quiz_id: abort(400)
    answer=Answer.query.filter_by(attempt_id=a.attempt_id,question_id=qid).first()
    if not answer: answer=Answer(attempt_id=a.attempt_id,question_id=qid); db.session.add(answer)
    answer.selected_option_id=oid
@bp.post('/attempt/<int:attempt_id>/save')
@role_required('Student')
def save_answer(attempt_id):
    a=get_attempt(attempt_id); expire(a)
    if a.is_submitted(): return jsonify(error='Attempt closed'),409
    data=request.get_json(silent=True) or request.form
    try: qid=int(data['question_id']); oid=int(data['option_id'])
    except (KeyError,ValueError,TypeError): abort(400)
    save(a,qid,oid); db.session.commit(); return jsonify(saved=True)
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
        db.session.flush(); db.session.expire(a,['answers']); grade(a)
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

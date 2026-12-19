from flask import Blueprint, g, request, abort, render_template, redirect, url_for
from controllers.auth import role_required
from repositories.family_repository import FamilyRepository as Repo
from models import User, ParentLink, Result, Attempt, Quiz, Course, RegradeRequest, Notification, utc_now
from decimal import Decimal, InvalidOperation
bp = Blueprint('family', __name__)

def released(r):
    return r.attempt.is_submitted() and r.attempt.quiz.results_release_time is not None and r.attempt.quiz.results_release_time <= utc_now()

def links(parent):
    return Repo.links(parent_id=parent)

def results(student):
    return Repo.results(student)

def notify(uid, message):
    Repo.add(Notification(user_id=uid, message=message, status='unread'))

@bp.route('/admin/parents', methods=['GET','POST'])
@role_required('Admin')
def parents():
    if request.method == 'POST':
        p=Repo.get(User, request.form.get('parent_id', type=int)) if request.form.get('parent_id', type=int) else None
        s=Repo.get(User, request.form.get('student_id', type=int)) if request.form.get('student_id', type=int) else None
        if not p or not s or p.role!='Parent' or s.role!='Student': abort(400)
        if not Repo.links(parent_id=p.user_id, student_id=s.user_id):
            Repo.add(ParentLink(parent_id=p.user_id, student_id=s.user_id)); Repo.commit()
        return redirect(url_for('family.parents'))
    return render_template('family_links.html', parents=Repo.users('Parent'), students=Repo.users('Student'), links=Repo.links())

@bp.post('/admin/parents/<int:lid>/remove')
@role_required('Admin')
def unlink(lid):
    Repo.delete(Repo.require(ParentLink,lid)); Repo.commit()
    return redirect(url_for('family.parents'))

@bp.get('/parent/')
@role_required('Parent')
def dashboard():
    children=[]
    for link in links(g.user.user_id):
        child=Repo.get(User,link.student_id)
        if child and child.role=='Student': children.append((child,[r for r in results(child.user_id) if released(r)]))
    return render_template('family_dashboard.html',children=children)

@bp.get('/parent/notifications')
@role_required('Parent')
def notifications():
    # Generate one release notification per linked, released result on first visit.
    for link in links(g.user.user_id):
        for r in results(link.student_id):
            if released(r):
                message=f'Result #{r.result_id} is available for a linked student.'
                if not Repo.notifications(user_id=g.user.user_id,message=message): notify(g.user.user_id,message)
    Repo.commit()
    return render_template('family_notifications.html',items=Repo.notifications(user_id=g.user.user_id))

@bp.post('/parent/notifications/<int:nid>/read')
@role_required('Parent')
def read(nid):
    n=Repo.require(Notification,nid)
    if n.user_id!=g.user.user_id: abort(403)
    n.status='read'; Repo.commit()
    return redirect(url_for('family.notifications'))

@bp.route('/student/regrades', methods=['GET','POST'])
@role_required('Student')
def regrades():
    own=[r for r in results(g.user.user_id) if released(r)]
    if request.method=='POST':
        rid=request.form.get('result_id',type=int); reason=request.form.get('reason','').strip()
        if rid not in [r.result_id for r in own]: abort(403)
        if not reason or len(reason)>2000: abort(400)
        if not Repo.pending(rid):
            Repo.add(RegradeRequest(result_id=rid,reason=reason,status='pending')); Repo.commit()
        return redirect(url_for('family.regrades'))
    items=Repo.requests([r.result_id for r in own])
    return render_template('family_regrades.html',results=own,items=items)

def instructor_items(uid):
    return Repo.instructor_items(uid)

@bp.get('/instructor/regrades')
@role_required('Instructor')
def review():
    return render_template('family_review.html',items=instructor_items(g.user.user_id))

@bp.post('/instructor/regrades/<int:rid>')
@role_required('Instructor')
def resolve(rid):
    item=next((x for x in instructor_items(g.user.user_id) if x.request_id==rid),None)
    if not item: abort(403)
    if item.status!='pending': abort(409)
    decision=request.form.get('decision')
    if decision not in ('approved','rejected'): abort(400)
    r=Repo.get(Result,item.result_id)
    if decision=='approved':
        try: score=Decimal(request.form.get('score',''))
        except InvalidOperation: abort(400)
        if not score.is_finite() or score < 0 or score > r.total_marks: abort(400)
        try:
            if score != score.quantize(Decimal('.01')): abort(400)
        except InvalidOperation:
            abort(400)
        r.score=score; r.percentage=score*100/r.total_marks if r.total_marks else 0
    item.status=decision; Repo.commit()
    return redirect(url_for('family.review'))

@bp.post('/parent/notifications/read-all')
@role_required('Parent')
def read_all():
    for n in Repo.notifications(user_id=g.user.user_id):
        n.status='read'
    Repo.commit()
    return redirect(url_for('family.notifications'))

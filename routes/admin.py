"""
Admin routes: dashboard, manage complaints, user management.
"""
from flask import (Blueprint, render_template, redirect, url_for,
                   flash, request, abort, current_app, jsonify)
from flask_login import login_required, current_user
from models import db, Complaint, User
from forms import AdminUpdateComplaintForm, SearchForm
from functools import wraps

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    """Decorator that restricts access to admin users only."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin dashboard with stats overview."""
    total = Complaint.query.count()
    pending = Complaint.query.filter_by(status='Pending').count()
    in_progress = Complaint.query.filter_by(status='In Progress').count()
    resolved = Complaint.query.filter_by(status='Resolved').count()
    total_users = User.query.filter_by(role='user').count()

    # Recent complaints
    recent = Complaint.query.order_by(Complaint.created_at.desc()).limit(8).all()

    # Category breakdown
    categories = db.session.query(
        Complaint.category, db.func.count(Complaint.id)
    ).group_by(Complaint.category).all()

    # Priority breakdown
    priorities = db.session.query(
        Complaint.priority, db.func.count(Complaint.id)
    ).group_by(Complaint.priority).all()

    stats = {
        'total': total,
        'pending': pending,
        'in_progress': in_progress,
        'resolved': resolved,
        'total_users': total_users,
        'categories': dict(categories),
        'priorities': dict(priorities),
    }

    return render_template('admin_dashboard.html', stats=stats,
                           recent=recent, title='Admin Dashboard')


@admin_bp.route('/complaints')
@login_required
@admin_required
def all_complaints():
    """View all complaints with filters."""
    form = SearchForm(request.args, meta={'csrf': False})
    query = Complaint.query

    if form.q.data:
        term = f'%{form.q.data}%'
        query = query.filter(
            db.or_(Complaint.title.ilike(term), Complaint.description.ilike(term))
        )
    if form.status.data:
        query = query.filter_by(status=form.status.data)
    if form.category.data:
        query = query.filter_by(category=form.category.data)
    if form.priority.data:
        query = query.filter_by(priority=form.priority.data)

    page = request.args.get('page', 1, type=int)
    per_page = current_app.config.get('COMPLAINTS_PER_PAGE', 8)
    pagination = query.order_by(Complaint.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return render_template('admin_complaints.html', pagination=pagination,
                           form=form, title='All Complaints')


@admin_bp.route('/complaints/<int:complaint_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def manage_complaint(complaint_id):
    """Admin view/update a complaint."""
    complaint = Complaint.query.get_or_404(complaint_id)
    form = AdminUpdateComplaintForm(obj=complaint)

    if form.validate_on_submit():
        complaint.status = form.status.data
        complaint.admin_notes = form.admin_notes.data
        db.session.commit()
        flash(f'Complaint #{complaint.id} updated successfully.', 'success')
        return redirect(url_for('admin.all_complaints'))

    return render_template('admin_manage_complaint.html', complaint=complaint,
                           form=form, title=f'Manage Complaint #{complaint.id}')


@admin_bp.route('/complaints/<int:complaint_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_complaint(complaint_id):
    """Admin delete any complaint."""
    complaint = Complaint.query.get_or_404(complaint_id)
    db.session.delete(complaint)
    db.session.commit()
    flash(f'Complaint #{complaint_id} deleted.', 'info')
    return redirect(url_for('admin.all_complaints'))


@admin_bp.route('/users')
@login_required
@admin_required
def users():
    """Admin view all users."""
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin_users.html', users=all_users, title='All Users')


# ── REST API Endpoints ────────────────────────────────────────────────────────

@admin_bp.route('/api/complaints')
@login_required
@admin_required
def api_complaints():
    """REST API: return complaints as JSON."""
    complaints = Complaint.query.order_by(Complaint.created_at.desc()).all()
    data = [{
        'id': c.id,
        'title': c.title,
        'category': c.category,
        'priority': c.priority,
        'status': c.status,
        'user_id': c.user_id,
        'created_at': c.created_at.isoformat(),
    } for c in complaints]
    return jsonify({'complaints': data, 'total': len(data)})


@admin_bp.route('/api/stats')
@login_required
@admin_required
def api_stats():
    """REST API: return complaint stats as JSON."""
    stats = {
        'total': Complaint.query.count(),
        'pending': Complaint.query.filter_by(status='Pending').count(),
        'in_progress': Complaint.query.filter_by(status='In Progress').count(),
        'resolved': Complaint.query.filter_by(status='Resolved').count(),
    }
    return jsonify(stats)

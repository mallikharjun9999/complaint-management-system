"""
User-facing routes: dashboard, complaints CRUD.
"""
from flask import (Blueprint, render_template, redirect, url_for,
                   flash, request, abort, current_app)
from flask_login import login_required, current_user
from models import db, Complaint
from forms import ComplaintForm, SearchForm

user_bp = Blueprint('user', __name__)


@user_bp.route('/')
def index():
    """Root redirect."""
    if current_user.is_authenticated:
        if current_user.is_admin:
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('user.dashboard'))
    return redirect(url_for('auth.login'))


@user_bp.route('/dashboard')
@login_required
def dashboard():
    """User dashboard showing complaint stats and recent complaints."""
    if current_user.is_admin:
        return redirect(url_for('admin.dashboard'))

    complaints = Complaint.query.filter_by(user_id=current_user.id)\
                                .order_by(Complaint.created_at.desc()).all()

    stats = {
        'total': len(complaints),
        'pending': sum(1 for c in complaints if c.status == 'Pending'),
        'in_progress': sum(1 for c in complaints if c.status == 'In Progress'),
        'resolved': sum(1 for c in complaints if c.status == 'Resolved'),
    }
    return render_template('dashboard.html', complaints=complaints[:5],
                           stats=stats, title='My Dashboard')


@user_bp.route('/complaints')
@login_required
def complaints():
    """List all complaints for current user with search/filter."""
    if current_user.is_admin:
        return redirect(url_for('admin.all_complaints'))

    form = SearchForm(request.args, meta={'csrf': False})
    query = Complaint.query.filter_by(user_id=current_user.id)

    # Filters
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

    return render_template('complaints.html', pagination=pagination,
                           form=form, title='My Complaints')


@user_bp.route('/complaints/new', methods=['GET', 'POST'])
@login_required
def create_complaint():
    """Create a new complaint."""
    if current_user.is_admin:
        abort(403)

    form = ComplaintForm()
    if form.validate_on_submit():
        complaint = Complaint(
            title=form.title.data.strip(),
            description=form.description.data.strip(),
            category=form.category.data,
            priority=form.priority.data,
            status='Pending',
            user_id=current_user.id
        )
        db.session.add(complaint)
        db.session.commit()
        flash('Your complaint has been submitted successfully!', 'success')
        return redirect(url_for('user.complaints'))

    return render_template('create_complaint.html', form=form,
                           title='Submit Complaint', legend='New Complaint')


@user_bp.route('/complaints/<int:complaint_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_complaint(complaint_id):
    """Edit a pending complaint (owner only)."""
    complaint = Complaint.query.get_or_404(complaint_id)

    # Authorization
    if complaint.user_id != current_user.id:
        abort(403)
    if not complaint.is_editable():
        flash('Only pending complaints can be edited.', 'warning')
        return redirect(url_for('user.complaints'))

    form = ComplaintForm(obj=complaint)
    if form.validate_on_submit():
        complaint.title = form.title.data.strip()
        complaint.description = form.description.data.strip()
        complaint.category = form.category.data
        complaint.priority = form.priority.data
        db.session.commit()
        flash('Complaint updated successfully.', 'success')
        return redirect(url_for('user.complaints'))

    return render_template('create_complaint.html', form=form,
                           title='Edit Complaint', legend='Edit Complaint')


@user_bp.route('/complaints/<int:complaint_id>/delete', methods=['POST'])
@login_required
def delete_complaint(complaint_id):
    """Delete a pending complaint (owner only)."""
    complaint = Complaint.query.get_or_404(complaint_id)

    if complaint.user_id != current_user.id:
        abort(403)
    if not complaint.is_editable():
        flash('Only pending complaints can be deleted.', 'warning')
        return redirect(url_for('user.complaints'))

    db.session.delete(complaint)
    db.session.commit()
    flash('Complaint deleted.', 'info')
    return redirect(url_for('user.complaints'))


@user_bp.route('/complaints/<int:complaint_id>')
@login_required
def view_complaint(complaint_id):
    """View a single complaint detail."""
    complaint = Complaint.query.get_or_404(complaint_id)
    if complaint.user_id != current_user.id and not current_user.is_admin:
        abort(403)
    return render_template('view_complaint.html', complaint=complaint,
                           title=f'Complaint #{complaint.id}')

"""
Database models for the Complaint Management System.
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    """User model - supports both regular users and admins."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(10), nullable=False, default='user')  # 'admin' or 'user'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

    # Relationship
    complaints = db.relationship('Complaint', backref='author', lazy='dynamic',
                                  foreign_keys='Complaint.user_id')

    def set_password(self, password):
        """Hash and store the password."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verify password against stored hash."""
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self):
        """Check if the user has admin role."""
        return self.role == 'admin'

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'


class Complaint(db.Model):
    """Complaint model."""
    __tablename__ = 'complaints'

    # Status and Priority choices
    STATUS_CHOICES = ['Pending', 'In Progress', 'Resolved']
    PRIORITY_CHOICES = ['Low', 'Medium', 'High']
    CATEGORY_CHOICES = ['Technical', 'Billing', 'Service', 'Product', 'HR', 'Other']

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False, default='Other')
    priority = db.Column(db.String(10), nullable=False, default='Medium')
    status = db.Column(db.String(20), nullable=False, default='Pending')
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    admin_notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship for assigned admin
    assignee = db.relationship('User', foreign_keys=[assigned_to], backref='assigned_complaints')

    def is_editable(self):
        """A complaint can only be edited/deleted if it's still Pending."""
        return self.status == 'Pending'

    @property
    def priority_badge(self):
        """Returns Bootstrap badge class for priority."""
        mapping = {'Low': 'success', 'Medium': 'warning', 'High': 'danger'}
        return mapping.get(self.priority, 'secondary')

    @property
    def status_badge(self):
        """Returns Bootstrap badge class for status."""
        mapping = {'Pending': 'secondary', 'In Progress': 'primary', 'Resolved': 'success'}
        return mapping.get(self.status, 'secondary')

    def __repr__(self):
        return f'<Complaint #{self.id} - {self.title[:30]}>'

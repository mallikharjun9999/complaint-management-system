"""
WTForms form definitions for the Complaint Management System.
"""
from flask_wtf import FlaskForm
from wtforms import (StringField, PasswordField, TextAreaField,
                     SelectField, SubmitField, BooleanField, SearchField)
from wtforms.validators import (DataRequired, Email, Length, EqualTo,
                                ValidationError, Optional)
from models import User


# ── Authentication Forms ──────────────────────────────────────────────────────

class RegistrationForm(FlaskForm):
    """Form for new user registration."""
    username = StringField('Username', validators=[
        DataRequired(), Length(min=3, max=80, message='Username must be 3–80 characters.')
    ])
    email = StringField('Email', validators=[
        DataRequired(), Email(message='Enter a valid email address.')
    ])
    password = PasswordField('Password', validators=[
        DataRequired(), Length(min=6, message='Password must be at least 6 characters.')
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(), EqualTo('password', message='Passwords must match.')
    ])
    submit = SubmitField('Register')

    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('Username already taken. Please choose another.')

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.lower()).first():
            raise ValidationError('Email already registered. Please log in.')


class LoginForm(FlaskForm):
    """Form for user login."""
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Login')


# ── Complaint Forms ───────────────────────────────────────────────────────────

class ComplaintForm(FlaskForm):
    """Form for creating or editing a complaint."""
    title = StringField('Title', validators=[
        DataRequired(), Length(min=5, max=200, message='Title must be 5–200 characters.')
    ])
    description = TextAreaField('Description', validators=[
        DataRequired(), Length(min=10, message='Description must be at least 10 characters.')
    ])
    category = SelectField('Category', choices=[
        ('Technical', 'Technical'),
        ('Billing', 'Billing'),
        ('Service', 'Service'),
        ('Product', 'Product'),
        ('HR', 'HR'),
        ('Other', 'Other'),
    ], validators=[DataRequired()])
    priority = SelectField('Priority', choices=[
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
    ], validators=[DataRequired()])
    submit = SubmitField('Submit Complaint')


class AdminUpdateComplaintForm(FlaskForm):
    """Form for admins to update complaint status and notes."""
    status = SelectField('Status', choices=[
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Resolved', 'Resolved'),
    ], validators=[DataRequired()])
    admin_notes = TextAreaField('Admin Notes', validators=[Optional(), Length(max=1000)])
    submit = SubmitField('Update Complaint')


class SearchForm(FlaskForm):
    """Simple search/filter form."""
    q = StringField('Search', validators=[Optional()])
    status = SelectField('Status', choices=[
        ('', 'All Statuses'),
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Resolved', 'Resolved'),
    ], validators=[Optional()])
    category = SelectField('Category', choices=[
        ('', 'All Categories'),
        ('Technical', 'Technical'),
        ('Billing', 'Billing'),
        ('Service', 'Service'),
        ('Product', 'Product'),
        ('HR', 'HR'),
        ('Other', 'Other'),
    ], validators=[Optional()])
    priority = SelectField('Priority', choices=[
        ('', 'All Priorities'),
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
    ], validators=[Optional()])
    submit = SubmitField('Filter')

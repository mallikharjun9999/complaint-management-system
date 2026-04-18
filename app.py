"""
Main application entry point for the Complaint Management System.
Run with: python app.py
"""
import os
from flask import Flask, render_template
from flask_login import LoginManager
from config import config
from models import db, User
from flask_wtf.csrf import CSRFProtect

def create_app(config_name='default'):
    """Application factory."""
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Ensure database folder exists
    os.makedirs(os.path.join(os.path.dirname(__file__), 'database'), exist_ok=True)

    # Init extensions
    db.init_app(app)
    csrf = CSRFProtect(app)
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register Blueprints
    from routes.auth import auth_bp
    from routes.user import user_bp
    from routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(admin_bp)

    # Error handlers
    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template('errors/500.html'), 500

    return app


def seed_data(app):
    """Seed the database with an admin account and sample complaints."""
    with app.app_context():
        db.create_all()

        from models import Complaint
        from config import Config

        # Create admin if not exists
        if not User.query.filter_by(role='admin').first():
            admin = User(
                username=Config.ADMIN_USERNAME,
                email=Config.ADMIN_EMAIL,
                role='admin'
            )
            admin.set_password(Config.ADMIN_PASSWORD)
            db.session.add(admin)
            db.session.flush()

            # Create sample users
            users = []
            sample_users = [
                ('alice', 'alice@example.com', 'Alice123'),
                ('bob', 'bob@example.com', 'Bob12345'),
                ('charlie', 'charlie@example.com', 'Charlie1'),
            ]
            for uname, uemail, upass in sample_users:
                if not User.query.filter_by(username=uname).first():
                    u = User(username=uname, email=uemail, role='user')
                    u.set_password(upass)
                    db.session.add(u)
                    users.append(u)

            db.session.flush()

            # Sample complaints
            sample_complaints = [
                ('Login page not loading', 'The login page returns a 500 error since morning.',
                 'Technical', 'High', 'Pending', users[0] if users else None),
                ('Wrong invoice amount', 'My last invoice shows an incorrect amount.',
                 'Billing', 'High', 'In Progress', users[0] if users else None),
                ('Slow customer support', 'Waited 3 days for a response on ticket #442.',
                 'Service', 'Medium', 'Pending', users[1] if len(users) > 1 else None),
                ('Defective product received', 'The item I received is damaged.',
                 'Product', 'High', 'Resolved', users[1] if len(users) > 1 else None),
                ('Leave policy clarification', 'Need clarity on the new WFH leave policy.',
                 'HR', 'Low', 'Pending', users[2] if len(users) > 2 else None),
                ('App crashes on mobile', 'The mobile app crashes whenever I try to upload files.',
                 'Technical', 'Medium', 'In Progress', users[2] if len(users) > 2 else None),
            ]

            for title, desc, cat, pri, status, user in sample_complaints:
                if user:
                    c = Complaint(
                        title=title, description=desc, category=cat,
                        priority=pri, status=status, user_id=user.id
                    )
                    db.session.add(c)

            db.session.commit()
            print("✅ Database seeded with admin, sample users, and complaints.")
        else:
            print("ℹ️  Database already initialized.")


if __name__ == '__main__':
    app = create_app('development')
    seed_data(app)
    print("\n🚀 Complaint Management System running at http://127.0.0.1:5000/")
    print("🔐 Admin login → Email: admin@cms.com | Password: Admin@1234\n")
    app.run(debug=True, host='0.0.0.0', port=5000)

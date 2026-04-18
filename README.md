# 🛡️ Complaint Management System

A full-featured, production-ready **Complaint Management System** built with **Flask**, **SQLAlchemy**, **Flask-Login**, and **Bootstrap 5**. Users can submit and track complaints while admins can manage, update, and resolve them through a clean dashboard.

---

## ✨ Features

### 🔐 Authentication
- User Registration & Login/Logout
- Secure password hashing (Werkzeug)
- Role-based access control (Admin / User)
- CSRF protection on all forms
- "Remember Me" functionality

### 📢 User Features
- Submit complaints with title, description, category, and priority
- View all personal complaints with search & filter
- Track complaint status (Pending → In Progress → Resolved)
- Edit or delete complaints (only while Pending)
- Detailed view with admin notes

### 🛠️ Admin Features
- Admin dashboard with statistics and charts
- View all complaints across all users
- Filter complaints by status, category, priority, or search term
- Update complaint status and add admin notes
- Delete any complaint
- View all registered users
- REST API endpoints (`/admin/api/complaints`, `/admin/api/stats`)

---

## 🗂️ Project Structure

```
complaint_management/
├── app.py                  # App factory & entry point
├── config.py               # Configuration settings
├── models.py               # SQLAlchemy models (User, Complaint)
├── forms.py                # Flask-WTF forms
├── requirements.txt
├── README.md
│
├── routes/
│   ├── __init__.py
│   ├── auth.py             # Register, Login, Logout
│   ├── user.py             # User dashboard & complaint CRUD
│   └── admin.py            # Admin dashboard, manage complaints, API
│
├── templates/
│   ├── base.html           # Base layout with navbar
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html      # User dashboard
│   ├── complaints.html     # User complaint list
│   ├── create_complaint.html
│   ├── view_complaint.html
│   ├── admin_dashboard.html
│   ├── admin_complaints.html
│   ├── admin_manage_complaint.html
│   ├── admin_users.html
│   └── errors/
│       ├── 403.html
│       ├── 404.html
│       └── 500.html
│
├── static/
│   ├── css/style.css
│   └── js/main.js
│
└── database/
    └── app.db              # SQLite database (auto-created)
```

---

## ⚙️ Installation & Setup

### 1. Clone / Extract the project
```bash
cd complaint_management
```

### 2. Create a virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the application
```bash
python app.py
```

The app will:
- Auto-create the SQLite database at `database/app.db`
- Seed an admin account and sample data on first run
- Start the development server at **http://127.0.0.1:5000/**

---

## 🔐 Default Credentials

| Role  | Email               | Password    |
|-------|---------------------|-------------|
| Admin | admin@cms.com       | Admin@1234  |
| User  | alice@example.com   | Alice123    |
| User  | bob@example.com     | Bob12345    |
| User  | charlie@example.com | Charlie1    |

---

## 🌐 Key Routes

| URL                              | Description                    |
|----------------------------------|--------------------------------|
| `/`                              | Root redirect (auto-routes)    |
| `/login`                         | Login page                     |
| `/register`                      | User registration              |
| `/logout`                        | Logout                         |
| `/dashboard`                     | User dashboard                 |
| `/complaints`                    | User complaint list            |
| `/complaints/new`                | Submit new complaint           |
| `/complaints/<id>`               | View complaint detail          |
| `/complaints/<id>/edit`          | Edit complaint (Pending only)  |
| `/admin/dashboard`               | Admin dashboard                |
| `/admin/complaints`              | Admin – all complaints         |
| `/admin/complaints/<id>`         | Admin – manage complaint       |
| `/admin/users`                   | Admin – all users              |
| `/admin/api/complaints`          | REST API – complaints JSON     |
| `/admin/api/stats`               | REST API – stats JSON          |

---

## 🧰 Tech Stack

| Layer        | Technology                    |
|--------------|-------------------------------|
| Backend      | Flask 3.x (Python)            |
| ORM          | SQLAlchemy + Flask-SQLAlchemy |
| Auth         | Flask-Login                   |
| Forms        | Flask-WTF + WTForms           |
| Database     | SQLite                        |
| Frontend     | Bootstrap 5.3 + Bootstrap Icons|
| Security     | CSRF tokens, password hashing |

---

## 📸 Screenshots

> _(Replace placeholders with actual screenshots after running the app)_

| Page               | Screenshot                    |
|--------------------|-------------------------------|
| Login              | `screenshots/login.png`       |
| User Dashboard     | `screenshots/dashboard.png`   |
| Submit Complaint   | `screenshots/submit.png`      |
| Admin Dashboard    | `screenshots/admin.png`       |
| Admin Complaints   | `screenshots/admin_list.png`  |

---

## 🔒 Security Notes

- Change `SECRET_KEY` in `config.py` before deploying to production
- Use environment variables for secrets in production
- Switch to PostgreSQL/MySQL for production deployments
- Enable HTTPS in production

---

## 📄 License

MIT License — free to use and modify.

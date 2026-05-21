# 🎓 EduTrack ERP — Institutional Academic Suite

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python" alt="Python Version" />
  <img src="https://img.shields.io/badge/Flask-3.0.3-green?style=for-the-badge&logo=flask" alt="Flask Version" />
  <img src="https://img.shields.io/badge/SQLAlchemy-2.0-red?style=for-the-badge&logo=sqlite" alt="SQLAlchemy Version" />
  <img src="https://img.shields.io/badge/Bootstrap-5.3-purple?style=for-the-badge&logo=bootstrap" alt="Bootstrap Version" />
  <img src="https://img.shields.io/badge/License-MIT-brightgreen?style=for-the-badge" alt="License" />
</p>

A production-grade, role-based Academic Enterprise Resource Planning (ERP) web application built with Python Flask, SQLAlchemy ORM, and Jinja2 for automating student lifecycle and classroom administration operations. Designed for academic submission and real-world deployment.

## 📖 Overview
The EduTrack ERP system streamlines the complete lifecycle of educational operations — including academic course cataloging, user registration approvals, role-based student and teacher portals, class scheduling, daily lecture attendance compliance, continuous internal assessment grading, and diagnostic analytical exports. 

The system enforces strict role-based access control (Administrator, Faculty, and Student), provides a responsive and beautiful Bootstrap 5 dashboard, and manages relational data integrity via SQLAlchemy foreign keys.

---

## 🌟 Key Features & Capabilities

| Module | Capabilities |
| ------ | ------------ |
| **Authentication & Authorization** | Secure custom session-based user authentication, role-based dashboard redirection, and strict route protection. |
| **Academic Roster Management** | Full CRUD operations for semesters, courses, active classroom divisions, and specific subject codes. |
| **Faculty Allocation** | Dynamic mapping of professors, guest lecturers, and coordinators to active subject codes and academic schedules. |
| **Attendance Compliance** | Real-time daily classroom lecture attendance logging with detailed subject-wise percentage summaries for students. |
| **Continuous Evaluation** | Seamless gradebook engine for marking assessments, tracking subject GPA distribution, and aggregate grade sheet view. |
| **Leave Management** | Digital approval workflows allowing faculty members to request, modify, and track leave applications. |
| **Digital Credentials** | Printer-friendly dynamic student identity cards with active status, photos, and institutional barcodes. |
| **Diagnostics & CSV Exports** | Downloader desk in Admin settings to export live faculty rosters and security logs directly to downloadable CSVs. |

---

## 🛠️ Technology Stack & Core Architecture

| Layer | Technology | Version / Stack |
| ----- | ---------- | --------------- |
| **Backend Engine** | Python, Flask | 3.12+ / 3.0.3 |
| **Database ORM** | Flask-SQLAlchemy, SQLAlchemy | 3.1.1 / 2.0.49 |
| **Templating** | Jinja2 Templates Engine | 3.1.4 |
| **Frontend UI** | HTML5, Vanilla CSS3 (custom variable glassmorphism), Bootstrap, Vanilla JS | 5.3+ |
| **Security Layer** | Werkzeug Security (cryptographic hashing), Flask-Session | Secure Cookie/Session |
| **Database Engine** | SQLite3 Relational Database | Built-in |

---

## 📂 Project Structure

```text
edutrack-erp/
│
├── app.py                         # Main Flask application, routing, and database models
├── init_db.py                     # Relational database initialization & seed engine
├── requirements.txt               # Strict Python dependencies index
├── .gitignore                     # Git tracking exclusions
├── README.md                      # Complete system documentation (This file)
│
├── instance/                      # Database runtime directory (auto-generated)
│   └── edutrack.db                # SQLite3 relational database file
│
├── static/                        # Shared static assets
│   └── css/                       
│       ├── admin.css              # Custom styling for Admin panel operations
│       ├── base.css               # Core styling tokens (HSL, dark mode, animation)
│       ├── student.css            # Custom styling for Student analytics cards
│       └── teacher.css            # Custom styling for Teacher assessment dashboards
│
└── templates/                     # User interface layout directory
    ├── admin/                     # Admin CRUD & system view schemas
    │   ├── core/                  # Core Admin Dashboards & diagnostics
    │   │   ├── admin_dashboard.jinja
    │   │   ├── admin_logs.jinja
    │   │   └── admin_reports.jinja
    │   ├── management/            # Classroom allocation, exam planning, semester settings
    │   │   ├── manage_classrooms.jinja
    │   │   ├── manage_exams.jinja
    │   │   └── manage_semesters.jinja
    │   ├── system/                # Diagnostics backups, notifications, configurations
    │   │   ├── admin_activity_logs.jinja
    │   │   ├── admin_backup.jinja
    │   │   ├── admin_notifications.jinja
    │   │   └── admin_settings.jinja
    │   ├── add.jinja              # Dynamic record generators
    │   ├── add_course.jinja
    │   ├── add_department.jinja
    │   ├── add_exam.jinja
    │   ├── add_subject.jinja
    │   ├── add_teacher.jinja
    │   ├── add_timetable.jinja
    │   ├── edit.jinja
    │   ├── teacher_list.jinja
    │   ├── admin_requests.jinja
    │   └── admin_users.jinja
    │
    ├── teacher/                   # Staff core views
    │   ├── academics/             # Academic analytics
    │   │   └── student_performance.jinja
    │   ├── communication/         # Assignment managers, coordinator notifications
    │   │   ├── assignment_upload.jinja
    │   │   └── teacher_notifications.jinja
    │   ├── core/                  # Faculty leave requests & timetables
    │   │   ├── leave_request.jinja
    │   │   └── teacher_timetable.jinja
    │   ├── attendance_report.jinja
    │   ├── enter_marks.jinja
    │   ├── mark_attendance.jinja
    │   ├── student_list.jinja
    │   ├── teacher_classes.jinja
    │   ├── teacher_dashboard.jinja
    │   └── teacher_profile.jinja
    │
    ├── user/                      # Student Hub views
    │   ├── academics/             # Attendance, exams & history tracking
    │   │   ├── assignment_submission.jinja
    │   │   ├── attendance_history.jinja
    │   │   └── marks_history.jinja
    │   ├── administrative/        # Payment sheets, administrative document downloads
    │   │   ├── download_reports.jinja
    │   │   ├── fee_status.jinja
    │   │   └── student_id_card.jinja
    │   ├── core/                  # Achievement badges, notifications
    │   │   ├── achievement_badges.jinja
    │   │   └── student_notifications.jinja
    │   ├── results.jinja
    │   ├── student_id_card.jinja
    │   ├── student_profile.jinja
    │   ├── user_dashboard.jinja
    │   └── view_timetable.jinja
    │
    ├── base.jinja                 # Global master template (navigation & footer)
    ├── change_password.jinja      # Secure password modification forms
    ├── contact.jinja              # Department contact support page
    ├── forgot_password.jinja      # Account recovery requests
    ├── help.jinja                 # Institutional user guidelines & FAQ
    ├── home.jinja                 # Interactive landing welcome gate
    ├── login.jinja                # Staff authentication portal
    ├── profile.jinja              # Custom user fallback profiles
    ├── register.jinja             # Student self-registration gate
    └── student_login.jinja        # Student hub authentication page
```

### 📂 Directory Guide

| Directory | Purpose |
| --------- | ------- |
| `static/css/` | Modular Cascading Style Sheets tailored per role to ensure beautiful contrast and responsive layouts. |
| `templates/admin/` | Administrative views covering subject creation, class assignments, backup controls, and action logs. |
| `templates/teacher/` | Faculty dashboard tools supporting leave requests, lecture session registers, and assessment logs. |
| `templates/user/` | Student analytics dashboard displaying attendance compliance, grade histories, and printable ID cards. |
| `instance/` | Auto-generated system directory housing the active SQLite3 relational database file. |

---

## ⚙️ Prerequisites & Setup Guide

Before getting started, make sure you have the following installed:
* **Python 3.10+** (tested on 3.12)
* **pip & virtualenv**
* **Git**

### Installation & Setup Steps:

#### 1. Clone the Repository
```bash
git clone https://github.com/your-username/edutrack-erp.git
cd edutrack-erp
```

#### 2. Create & Activate a Virtual Environment
```bash
# Generate virtual environment files
python -m venv vir_env

# Activate on Windows (PowerShell):
.\vir_env\Scripts\activate

# Activate on Linux / macOS:
source vir_env/bin/activate
```

#### 3. Install System Dependencies
```bash
pip install -r requirements.txt
```

#### 4. Run Relational Database Seed
Initializes all database tables and inserts comprehensive mock academic rosters, course programs, and credentials:
```bash
python init_db.py
```

---

## 🚀 Running the Web Portal

To execute the local Flask development server, run:
```bash
python app.py
```

Once running, the following interfaces are available:

| Interface | URL |
| --------- | --- |
| **Web Portal Main Page** | [http://127.0.0.1:5000/](http://127.0.0.1:5000/) |
| **Faculty & Staff Portal** | [http://127.0.0.1:5000/login](http://127.0.0.1:5000/login) |
| **Student Hub Portal** | [http://127.0.0.1:5000/student-login](http://127.0.0.1:5000/student-login) |

---

## 🔑 Initial Seed Credentials (Testing & Evaluation)

Use the following accounts pre-seeded in the database to test different user portals:

| User Account | Role / Department Access | Username | Password |
| ------------ | ------------------------ | -------- | -------- |
| **Academic Coordinator** | System-Wide Admin | `admin` | `admin123` |
| **Course Professor** | Lecturer Desk | `mr_sharma` | `teacher123` |
| **Active Student** | Student Hub | `shruti` | `student123` |

---

## 🔑 User Roles & Workflows

| Role | Permissions | Typical Workflow |
| ---- | ----------- | ---------------- |
| **Admin** | Full system control, academic registrations, faculty allocation, system diagnostics. | Configure active classes, approve pending student registrations, assign teachers to subjects, download CSV system backups. |
| **Teacher** | Access teacher dashboard, record attendance, enter grades, request coordinator leave. | View assigned subjects, log daily lecture attendance compliance credits, input continuous internal evaluation marks. |
| **Student** | Read-only access to academic timetables, attendance history, grades, and ID generator. | View weekly class schedule grid, monitor daily attendance compliance percentage, view aggregate grade reports, print dynamic digital ID card. |

---

## 📝 Comprehensive Testing Checklist

Work through the following scenarios to validate the core capabilities of the platform:

1. **Authentication Compliance:** Attempt logging in with incorrect credentials. Try bypassing authorization checks (e.g. going directly to `/admin` when logged in as `shruti`) to test route protection rules.
2. **Grade Entry Workflow:** Sign in as `mr_sharma`. Select a course, click **Enter Marks**, record continuous assessment grades, and confirm updates.
3. **Student Profile Registration:** Register a new student profile on the homepage. Sign in as `admin`, navigate to **System Requests**, accept the registration, and link it securely.
4. **Digital ID Generation:** Sign in as `shruti`. Navigate to **Administrative Desk**, click on **Digital ID Card**, and view or print the generated print-friendly identity card.
5. **CSV Analytical Export:** Sign in as `admin`, navigate to **System Settings/Backup**, and click the "Download Diagnostics" buttons to download live faculty registers and system activity logs as CSV files.

---

## ⚖️ License
Distributed under the MIT License. Developed for academic purposes. Feel free to use and distribute for non-commercial educational research with appropriate attribution.

## 🤝 Acknowledgements
* **Flask Developers:** For providing a lightweight, incredibly robust WSGI framework.
* **SQLAlchemy Contributors:** For the beautiful, powerful declarative mapping ORM.
* **Bootstrap 5 Team:** For responsive, clean grid layouts and modern interface components.

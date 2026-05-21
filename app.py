import os
import csv
from datetime import datetime
from io import StringIO
from functools import wraps
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    make_response,
)
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = "edutrack_custom_secret_key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///edutrack.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(50), default="user")
    bio = db.Column(db.Text, nullable=True)
    photo = db.Column(db.String(255), nullable=True, default="default.png")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Department(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    code = db.Column(db.String(50), unique=True, nullable=False)
    courses = db.relationship("Course", backref="department", lazy=True)
    students = db.relationship("Student", backref="dept", lazy=True)
    teachers = db.relationship("Teacher", backref="dept", lazy=True)


class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey("department.id"), nullable=False)
    students = db.relationship("Student", backref="course_ref", lazy=True)


class Teacher(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    subject = db.Column(db.String(150), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey("department.id"), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)


class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey("department.id"), nullable=True)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id"), nullable=True)
    year = db.Column(db.String(50), nullable=False)
    contact_no = db.Column(db.String(20), nullable=False)
    marks = db.Column(db.Integer, default=0)
    attendance = db.Column(db.Integer, default=0)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)


class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    code = db.Column(db.String(50), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id"), nullable=False)


class DailyAttendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False)
    student = db.relationship('Student', backref='attendances')


class Exam(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    date = db.Column(db.Date, nullable=False)


class Mark(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    exam_id = db.Column(db.Integer, db.ForeignKey("exam.id"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subject.id"), nullable=False)
    marks_obtained = db.Column(db.Float, nullable=False)
    max_marks = db.Column(db.Float, nullable=False, default=100.0)
    student = db.relationship('Student', backref='exam_marks')
    exam = db.relationship('Exam', backref='marks')
    subject = db.relationship('Subject', backref='marks')


class Timetable(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subject.id"), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey("teacher.id"), nullable=False)
    day_of_week = db.Column(db.String(20), nullable=False)
    start_time = db.Column(db.String(20), nullable=False)
    end_time = db.Column(db.String(20), nullable=False)
    course = db.relationship('Course', backref='timetables')
    subject = db.relationship('Subject', backref='timetables')
    teacher = db.relationship('Teacher', backref='timetables')


class ActivityLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    username = db.Column(db.String(150))
    action = db.Column(db.String(500))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)


class LinkRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    username = db.Column(db.String(150), nullable=False)
    real_name = db.Column(db.String(150), nullable=False)
    course_info = db.Column(db.String(150), nullable=False)
    status = db.Column(db.String(50), default="Pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text, nullable=False)
    target_role = db.Column(db.String(50), default="all")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Semester(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    is_active = db.Column(db.Boolean, default=False)

class Classroom(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    room_number = db.Column(db.String(50), nullable=False, unique=True)
    capacity = db.Column(db.Integer, nullable=False)
    building = db.Column(db.String(150), nullable=False)

class LeaveRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey("teacher.id"), nullable=False)
    reason = db.Column(db.Text, nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(50), default="Pending")

class Assignment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id"), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey("teacher.id"), nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AssignmentSubmission(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    assignment_id = db.Column(db.Integer, db.ForeignKey("assignment.id"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    content = db.Column(db.Text, nullable=False)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)

class Fee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    amount_due = db.Column(db.Float, nullable=False)
    amount_paid = db.Column(db.Float, default=0.0)
    due_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(50), default="Unpaid")

class Badge(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    awarded_at = db.Column(db.DateTime, default=datetime.utcnow)


# --- Helper Functions ---
def log_activity(action):
    if "user_id" in session:
        log = ActivityLog(
            user_id=session["user_id"], username=session["username"], action=action
        )
        db.session.add(log)
        db.session.commit()


def update_database_summary():
    users = User.query.all()
    students = Student.query.all()
    try:
        with open("database_summary.txt", "w") as f:
            f.write("=== USER ACCOUNTS ===\n")
            for u in users:
                f.write(f"ID: {u.id} | Username: {u.username} | Email: {u.email} | Role: {u.role}\n")
            f.write("\n=== STUDENT RECORDS ===\n")
            for s in students:
                f.write(f"Name: {s.name} | Dept: {s.department} | Marks: {s.marks} | Attendance: {s.attendance}%\n")
    except Exception as e:
        pass


# --- Authentication Decorators ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session or session.get("role") != "admin":
            flash("Admin access is required to view this page.", "error")
            return redirect(url_for("user_dashboard"))
        return f(*args, **kwargs)

    return decorated_function


def teacher_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session or session.get("role") not in ["admin", "teacher"]:
            flash("Teacher access is required to view this page.", "error")
            return redirect(url_for("user_dashboard"))
        return f(*args, **kwargs)

    return decorated_function


# --- Public Routes ---
@app.route("/")
def home():
    if "user_id" in session:
        role = session.get("role")
        if role == "admin": return redirect(url_for("admin_dashboard"))
        elif role == "teacher": return redirect(url_for("teacher_dashboard"))
        else: return redirect(url_for("user_dashboard"))
    return render_template("home.jinja")


# --- Authentication Routes ---
@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(
            url_for(
                "admin_dashboard"
                if session.get("role") == "admin"
                else "user_dashboard"
            )
        )
    if request.method == "POST":
        login_identifier = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter(
            (User.username.ilike(login_identifier))
            | (User.email.ilike(login_identifier))
        ).first()
        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            session["username"] = user.username
            session["role"] = user.role
            log_activity("Logged in")
            flash(f"Welcome back, {user.username}!", "success")
            if user.role == "admin": return redirect(url_for("admin_dashboard"))
            elif user.role == "teacher": return redirect(url_for("teacher_dashboard"))
            else: return redirect(url_for("user_dashboard"))
        flash("Invalid username or password", "error")
    return render_template("login.jinja")


@app.route("/login/admin")
def admin_login():
    return login()


@app.route("/login/student", methods=["GET", "POST"])
def student_login():
    if "user_id" in session:
        return redirect(url_for("user_dashboard"))
    if request.method == "POST":
        login_identifier = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter(
            (User.username.ilike(login_identifier))
            | (User.email.ilike(login_identifier))
        ).first()
        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            session["username"] = user.username
            session["role"] = user.role
            log_activity("Logged in via Student Portal")
            flash(f"Welcome back, {user.username}!", "success")
            return redirect(url_for("user_dashboard"))
        flash("Invalid Student Credentials", "error")
    return render_template("student_login.jinja")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        if User.query.filter(
            (User.username.ilike(username)) | (User.email.ilike(email))
        ).first():
            flash("Username or Email already exists", "error")
        else:
            is_first_user = User.query.count() == 0
            role = "admin" if is_first_user else "user"
            new_user = User(
                username=username,
                email=email,
                password=generate_password_hash(password),
                role=role,
            )
            db.session.add(new_user)
            db.session.commit()
            session["user_id"] = new_user.id
            session["username"] = new_user.username
            session["role"] = new_user.role
            student = Student.query.filter(Student.name.ilike(username)).first()
            if student:
                student.user_id = new_user.id
                db.session.commit()
            update_database_summary()
            log_activity("Registered a new account")
            flash("Registration successful!", "success")
            if role == "admin": return redirect(url_for("admin_dashboard"))
            elif role == "teacher": return redirect(url_for("teacher_dashboard"))
            else: return redirect(url_for("user_dashboard"))
    return render_template("register.jinja")


@app.route("/logout")
def logout():
    log_activity("Logged out")
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))


# --- Common Pages ---
@app.route("/profile")
@login_required
def profile():
    user = User.query.get(session["user_id"])
    return render_template("profile.jinja", user=user)


@app.route("/profile/edit", methods=["POST"])
@login_required
def edit_profile():
    user = User.query.get(session["user_id"])
    user.email = request.form.get("email")
    user.bio = request.form.get("bio")
    db.session.commit()
    log_activity("Updated profile information")
    flash("Profile updated successfully!", "success")
    return redirect(url_for("profile"))


@app.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    if request.method == "POST":
        old_pass = request.form.get("old_password")
        new_pass = request.form.get("new_password")
        user = User.query.get(session["user_id"])
        if check_password_hash(user.password, old_pass):
            user.password = generate_password_hash(new_pass)
            db.session.commit()
            log_activity("Changed account password")
            flash("Password changed successfully!", "success")
            return redirect(url_for("profile"))
        flash("Current password incorrect", "error")
    return render_template("change_password.jinja")


# --- Admin Management Routes ---
@app.route("/admin/users")
@login_required
@admin_required
def admin_users():
    users = User.query.all()
    return render_template("admin/admin_users.jinja", users=users)


@app.route("/admin/users/delete/<int:user_id>", methods=["POST"])
@login_required
@admin_required
def delete_user(user_id):
    if user_id == session["user_id"]:
        flash("You cannot delete your own admin account!", "error")
    else:
        user = User.query.get_or_404(user_id)
        log_activity(f"Deleted user account: {user.username}")
        db.session.delete(user)
        db.session.commit()
        update_database_summary()
        flash("User deleted successfully!", "success")
    return redirect(url_for("admin_users"))


@app.route("/admin/logs")
@login_required
@admin_required
def admin_logs():
    logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).limit(100).all()
    return render_template("admin/admin_logs.jinja", logs=logs)


@app.route("/admin/reports")
@login_required
@admin_required
def admin_reports():
    return render_template("admin/admin_reports.jinja")


@app.route("/admin/requests")
@login_required
@admin_required
def admin_requests():
    pending_requests = LinkRequest.query.filter_by(status="Pending").all()
    unlinked_students = Student.query.filter_by(user_id=None).all()
    return render_template("admin/admin_requests.jinja", requests=pending_requests, students=unlinked_students)


@app.route("/admin/requests/link/<int:request_id>", methods=["POST"])
@login_required
@admin_required
def process_link_request(request_id):
    req = LinkRequest.query.get_or_404(request_id)
    student_id = request.form.get("student_id")
    
    if student_id == "reject":
        req.status = "Rejected"
        db.session.commit()
        log_activity(f"Rejected link request from {req.username}")
        flash("Link request has been rejected.", "info")
    elif student_id:
        student = Student.query.get(student_id)
        if student:
            student.user_id = req.user_id
            req.status = "Resolved"
            db.session.commit()
            log_activity(f"Linked user {req.username} to student {student.name}")
            flash(f"User {req.username} successfully linked to student {student.name}!", "success")
            
    return redirect(url_for("admin_requests"))


@app.route("/export/students")
@login_required
@admin_required
def export_students():
    students = Student.query.all()
    si = StringIO()
    cw = csv.writer(si)
    cw.writerow(
        ["ID", "Name", "Course", "Department", "Year", "Contact", "Marks", "Attendance"]
    )
    for s in students:
        cw.writerow(
            [
                s.id,
                s.name,
                s.course_ref.name if s.course_ref else "",
                s.dept.name if s.dept else "",
                s.year,
                s.contact_no,
                s.marks,
                s.attendance,
            ]
        )
    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = "attachment; filename=students_report.csv"
    output.headers["Content-type"] = "text/csv"
    log_activity("Exported student data report")
    return output


@app.route("/export/teachers")
@login_required
@admin_required
def export_teachers():
    teachers = Teacher.query.all()
    si = StringIO()
    cw = csv.writer(si)
    cw.writerow(["ID", "Name", "Subject", "Department"])
    for t in teachers:
        cw.writerow([t.id, t.name, t.subject, t.dept.name if t.dept else ""])
    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = "attachment; filename=teachers_report.csv"
    output.headers["Content-type"] = "text/csv"
    log_activity("Exported teacher data report")
    return output


@app.route("/export/logs")
@login_required
@admin_required
def export_logs():
    logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).all()
    si = StringIO()
    cw = csv.writer(si)
    cw.writerow(["ID", "User", "Action", "Timestamp"])
    for log in logs:
        cw.writerow([log.id, log.username, log.action, log.timestamp.strftime('%Y-%m-%d %H:%M:%S')])
    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = "attachment; filename=activity_logs.csv"
    output.headers["Content-type"] = "text/csv"
    log_activity("Exported activity logs report")
    return output

# --- Dashboard Routes ---
@app.route("/admin")
@login_required
@admin_required
def admin_dashboard():
    query = request.args.get("q", "").lower()
    students = (
        Student.query.filter(Student.name.ilike(f"%{query}%")).all()
        if query
        else Student.query.all()
    )
    total_students = len(students)
    avg_marks = (
        sum(s.marks for s in students) // total_students if total_students > 0 else 0
    )
    avg_attendance = (
        sum(s.attendance for s in students) // total_students
        if total_students > 0
        else 0
    )
    top_performers = sum(1 for s in students if s.marks >= 90)
    total_users = User.query.count()
    total_teachers = Teacher.query.count()
    recent_logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).limit(5).all()
    return render_template(
        "admin/admin_dashboard.jinja",
        students=students,
        total=total_students,
        avg_marks=avg_marks,
        avg_attendance=avg_attendance,
        top_performers=top_performers,
        total_users=total_users,
        total_teachers=total_teachers,
        recent_logs=recent_logs,
        query=query,
    )


@app.route("/teacher")
@login_required
@teacher_required
def teacher_dashboard():
    teacher = Teacher.query.filter_by(user_id=session["user_id"]).first()
    students = Student.query.filter_by(department_id=teacher.department_id).all() if (teacher and teacher.department_id) else Student.query.all()
    total_students = len(students)
    return render_template("teacher/teacher_dashboard.jinja", students=students, total_students=total_students, teacher=teacher)


@app.route("/teacher/profile", methods=["GET", "POST"])
@login_required
@teacher_required
def teacher_profile():
    user = User.query.get(session["user_id"])
    teacher = Teacher.query.filter_by(user_id=user.id).first()
    if request.method == "POST":
        user.email = request.form.get("email")
        user.bio = request.form.get("bio")
        if teacher:
            teacher.name = request.form.get("name")
            teacher.subject = request.form.get("subject")
        db.session.commit()
        log_activity("Updated teacher profile")
        flash("Profile updated successfully!", "success")
        return redirect(url_for("teacher_profile"))
    return render_template("teacher/teacher_profile.jinja", user=user, teacher=teacher)


@app.route("/teacher/classes")
@login_required
@teacher_required
def teacher_classes():
    teacher = Teacher.query.filter_by(user_id=session["user_id"]).first()
    timetables = []
    if teacher:
        timetables = Timetable.query.filter_by(teacher_id=teacher.id).all()
    return render_template("teacher/teacher_classes.jinja", teacher=teacher, timetables=timetables)


@app.route("/teacher/students")
@login_required
@teacher_required
def teacher_students():
    teacher = Teacher.query.filter_by(user_id=session["user_id"]).first()
    query_str = request.args.get("q", "").strip()
    if teacher and teacher.department_id:
        student_query = Student.query.filter_by(department_id=teacher.department_id)
    else:
        student_query = Student.query
    if query_str:
        student_query = student_query.filter(Student.name.ilike(f"%{query_str}%"))
    students = student_query.all()
    return render_template("teacher/student_list.jinja", students=students, query=query_str)


@app.route("/dashboard")
@login_required
def user_dashboard():
    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))
    elif session.get("role") == "teacher":
        return redirect(url_for("teacher_dashboard"))
    
    my_record = Student.query.filter_by(user_id=session.get("user_id")).first()
    pending_request = LinkRequest.query.filter_by(user_id=session.get("user_id"), status="Pending").first()
    
    query = request.args.get("q", "").lower()
    students = (
        Student.query.filter(Student.name.ilike(f"%{query}%")).all()
        if query
        else Student.query.all()
    )
    total_students = len(students)
    avg_attendance = (
        sum(s.attendance for s in students) // total_students
        if total_students > 0
        else 0
    )
    return render_template(
        "user/user_dashboard.jinja",
        students=students,
        my_record=my_record,
        pending_request=pending_request,
        total=total_students,
        avg_attendance=avg_attendance,
        query=query,
    )


@app.route("/request_link", methods=["POST"])
@login_required
def request_link():
    user = User.query.get(session["user_id"])
    if user.role != "user":
        flash("Only standard users can request account linking.", "warning")
        return redirect(url_for("user_dashboard"))
        
    real_name = request.form.get("real_name", "").strip()
    course_info = request.form.get("course_info", "").strip()
    
    existing_req = LinkRequest.query.filter_by(user_id=user.id, status="Pending").first()
    if existing_req:
        flash("You already have a pending link request.", "info")
        return redirect(url_for("user_dashboard"))
        
    new_req = LinkRequest(
        user_id=user.id,
        username=user.username,
        real_name=real_name,
        course_info=course_info
    )
    db.session.add(new_req)
    db.session.commit()
    log_activity(f"Submitted account linking request for {real_name}")
    flash("Your request has been sent to the admin. Please wait for approval.", "success")
    return redirect(url_for("user_dashboard"))


# --- CRUD Routes ---
@app.route("/admin/departments/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_department():
    if request.method == "POST":
        d = Department(name=request.form.get("name"), code=request.form.get("code"))
        db.session.add(d)
        db.session.commit()
        log_activity(f"Added department: {d.name}")
        flash("Department added successfully!", "success")
        return redirect(url_for("admin_dashboard"))
    return render_template("admin/add_department.jinja")


@app.route("/admin/courses/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_course():
    if request.method == "POST":
        c = Course(name=request.form.get("name"), department_id=request.form.get("department_id"))
        db.session.add(c)
        db.session.commit()
        log_activity(f"Added course: {c.name}")
        flash("Course added successfully!", "success")
        return redirect(url_for("admin_dashboard"))
    departments = Department.query.all()
    return render_template("admin/add_course.jinja", departments=departments)


@app.route("/admin/teachers/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_teacher():
    if request.method == "POST":
        t = Teacher(
            name=request.form.get("name"), 
            subject=request.form.get("subject"), 
            department_id=request.form.get("department_id")
        )
        db.session.add(t)
        db.session.commit()
        log_activity(f"Added teacher: {t.name}")
        flash("Teacher added successfully!", "success")
        return redirect(url_for("admin_dashboard"))
    departments = Department.query.all()
    return render_template("admin/add_teacher.jinja", departments=departments)


@app.route("/admin/subjects/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_subject():
    if request.method == "POST":
        s = Subject(
            name=request.form.get("name"), 
            code=request.form.get("code"), 
            course_id=request.form.get("course_id")
        )
        db.session.add(s)
        db.session.commit()
        log_activity(f"Added subject: {s.name}")
        flash("Subject added successfully!", "success")
        return redirect(url_for("admin_dashboard"))
    courses = Course.query.all()
    return render_template("admin/add_subject.jinja", courses=courses)


@app.route("/admin/exams/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_exam():
    if request.method == "POST":
        date_obj = datetime.strptime(request.form.get("date"), '%Y-%m-%d').date()
        e = Exam(name=request.form.get("name"), date=date_obj)
        db.session.add(e)
        db.session.commit()
        log_activity(f"Added exam: {e.name}")
        flash("Exam added successfully!", "success")
        return redirect(url_for("admin_dashboard"))
    return render_template("admin/add_exam.jinja")


@app.route("/teacher/attendance", methods=["GET", "POST"])
@login_required
@teacher_required
def mark_attendance():
    if request.method == "POST":
        date_obj = datetime.strptime(request.form.get("date"), '%Y-%m-%d').date()
        student_id = request.form.get("student_id")
        status = request.form.get("status")
        
        att = DailyAttendance(student_id=student_id, date=date_obj, status=status)
        db.session.add(att)
        db.session.commit()
        log_activity(f"Marked attendance for student {student_id}")
        flash("Attendance recorded successfully!", "success")
        return redirect(url_for("teacher_dashboard"))
    students = Student.query.all()
    return render_template("teacher/mark_attendance.jinja", students=students)


@app.route("/teacher/marks", methods=["GET", "POST"])
@login_required
@teacher_required
def enter_marks():
    if request.method == "POST":
        m = Mark(
            student_id=request.form.get("student_id"),
            exam_id=request.form.get("exam_id"),
            subject_id=request.form.get("subject_id"),
            marks_obtained=float(request.form.get("marks_obtained")),
            max_marks=float(request.form.get("max_marks", 100))
        )
        db.session.add(m)
        db.session.commit()
        log_activity(f"Entered marks for student {m.student_id}")
        flash("Marks recorded successfully!", "success")
        return redirect(url_for("teacher_dashboard"))
    students = Student.query.all()
    exams = Exam.query.all()
    subjects = Subject.query.all()
    return render_template("teacher/enter_marks.jinja", students=students, exams=exams, subjects=subjects)


@app.route("/admin/timetable/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_timetable():
    if request.method == "POST":
        t = Timetable(
            course_id=request.form.get("course_id"),
            subject_id=request.form.get("subject_id"),
            teacher_id=request.form.get("teacher_id"),
            day_of_week=request.form.get("day_of_week"),
            start_time=request.form.get("start_time"),
            end_time=request.form.get("end_time")
        )
        db.session.add(t)
        db.session.commit()
        log_activity("Added timetable entry")
        flash("Timetable entry added!", "success")
        return redirect(url_for("admin_dashboard"))
    courses = Course.query.all()
    subjects = Subject.query.all()
    teachers = Teacher.query.all()
    return render_template("admin/add_timetable.jinja", courses=courses, subjects=subjects, teachers=teachers)


@app.route("/timetable")
@login_required
def view_timetable():
    timetables = Timetable.query.all()
    return render_template("user/view_timetable.jinja", timetables=timetables)


@app.route("/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_student():
    if request.method == "POST":
        s = Student(
            name=request.form.get("name"),
            course_id=request.form.get("course_id"),
            department_id=request.form.get("department_id"),
            year=request.form.get("year"),
            contact_no=request.form.get("contact_no"),
            marks=int(request.form.get("marks", 0)),
            attendance=int(request.form.get("attendance", 0)),
        )
        db.session.add(s)
        db.session.commit()
        update_database_summary()
        log_activity(f"Added new student: {s.name}")
        flash("Student added successfully!", "success")
        return redirect(url_for("admin_dashboard"))
    departments = Department.query.all()
    courses = Course.query.all()
    return render_template("admin/add.jinja", departments=departments, courses=courses)


@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
@login_required
@admin_required
def edit_student(student_id):
    s = Student.query.get_or_404(student_id)
    if request.method == "POST":
        s.name = request.form.get("name")
        s.course = request.form.get("course")
        s.department = request.form.get("department")
        s.year = request.form.get("year")
        s.contact_no = request.form.get("contact_no")
        s.marks = int(request.form.get("marks", 0))
        s.attendance = int(request.form.get("attendance", 0))
        db.session.commit()
        update_database_summary()
        log_activity(f"Updated student record: {s.name}")
        flash("Student updated successfully!", "success")
        return redirect(url_for("admin_dashboard"))
    return render_template("admin/edit.jinja", student=s)


@app.route("/delete/<int:student_id>", methods=["POST"])
@login_required
@admin_required
def delete_student(student_id):
    s = Student.query.get_or_404(student_id)
    log_activity(f"Deleted student record: {s.name}")
    db.session.delete(s)
    db.session.commit()
    update_database_summary()
    flash("Student deleted successfully!", "success")
    return redirect(url_for("admin_dashboard"))


# --- Support Routes ---
@app.route("/admin/teachers")
@login_required
@admin_required
def teacher_list():
    teachers = Teacher.query.all()
    return render_template("admin/teacher_list.jinja", teachers=teachers)


@app.route("/student/<int:student_id>/profile")
@login_required
def student_profile(student_id):
    student = Student.query.get_or_404(student_id)
    marks = Mark.query.filter_by(student_id=student_id).all()
    attendance_records = DailyAttendance.query.filter_by(student_id=student_id).order_by(DailyAttendance.date.desc()).limit(30).all()
    total_att = len(attendance_records)
    present = sum(1 for a in attendance_records if a.status == 'Present')
    att_pct = round((present / total_att) * 100) if total_att > 0 else 0
    return render_template("user/student_profile.jinja", student=student, marks=marks,
                           attendance_records=attendance_records, att_pct=att_pct)


@app.route("/student/<int:student_id>/id-card")
@login_required
def student_id_card(student_id):
    student = Student.query.get_or_404(student_id)
    return render_template("user/student_id_card.jinja", student=student)


@app.route("/attendance/report")
@login_required
@teacher_required
def attendance_report():
    from datetime import date as date_type
    filter_date = request.args.get("date", str(date_type.today()))
    filter_student = request.args.get("student_id", "")
    query = DailyAttendance.query
    if filter_date:
        try:
            d = datetime.strptime(filter_date, '%Y-%m-%d').date()
            query = query.filter_by(date=d)
        except ValueError:
            pass
    if filter_student:
        query = query.filter_by(student_id=filter_student)
    records = query.order_by(DailyAttendance.date.desc()).all()
    students = Student.query.all()
    return render_template("teacher/attendance_report.jinja", records=records, students=students,
                           filter_date=filter_date, filter_student=filter_student)


@app.route("/results")
@login_required
def results_page():
    students = Student.query.all()
    results = []
    for s in students:
        s_marks = Mark.query.filter_by(student_id=s.id).all()
        if s_marks:
            total_obtained = sum(m.marks_obtained for m in s_marks)
            total_max = sum(m.max_marks for m in s_marks)
            percentage = round((total_obtained / total_max) * 100, 2) if total_max > 0 else 0
            # GPA on 10-point scale
            gpa = round(percentage / 10, 2)
        else:
            percentage = s.marks  # fallback to overall marks
            gpa = round((s.marks / 100) * 10, 2)
        results.append({"student": s, "percentage": percentage, "gpa": gpa})
    results.sort(key=lambda x: x["percentage"], reverse=True)
    for i, r in enumerate(results):
        r["rank"] = i + 1
    return render_template("user/results.jinja", results=results)


@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = User.query.filter(User.email.ilike(email)).first()
        if user:
            flash("If that email exists, a reset link has been sent. (Demo mode — contact admin directly)", "info")
        else:
            flash("No account found with that email.", "error")
        return redirect(url_for("login"))
    return render_template("forgot_password.jinja")


@app.route("/help")
@login_required
def help_faq():
    return render_template("help.jinja")


@app.route("/contact", methods=["GET", "POST"])
@login_required
def contact_admin():
    if request.method == "POST":
        log_activity("Sent a support message to admin")
        flash("Message sent to administrator!", "success")
        return redirect(url_for("user_dashboard"))
    return render_template("contact.jinja")


# --- New Admin Features ---
@app.route("/admin/notifications", methods=["GET", "POST"])
@login_required
@admin_required
def admin_notifications():
    if request.method == "POST":
        n = Notification(
            title=request.form.get("title"),
            message=request.form.get("message"),
            target_role=request.form.get("target_role", "all")
        )
        db.session.add(n)
        db.session.commit()
        log_activity(f"Created notification: {n.title}")
        flash("Announcement sent successfully!", "success")
        return redirect(url_for("admin_notifications"))
    notifications = Notification.query.order_by(Notification.created_at.desc()).all()
    return render_template("admin/system/admin_notifications.jinja", notifications=notifications)

@app.route("/admin/backup")
@login_required
@admin_required
def admin_backup():
    total_students = Student.query.count()
    total_teachers = Teacher.query.count()
    total_users = User.query.count()
    total_logs = ActivityLog.query.count()
    return render_template("admin/system/admin_backup.jinja",
        total_students=total_students, total_teachers=total_teachers,
        total_users=total_users, total_logs=total_logs)

@app.route("/admin/settings", methods=["GET", "POST"])
@login_required
@admin_required
def admin_settings():
    if request.method == "POST":
        log_activity("Updated system settings")
        flash("Settings saved successfully!", "success")
        return redirect(url_for("admin_settings"))
    return render_template("admin/system/admin_settings.jinja")

@app.route("/admin/activity_logs")
@login_required
@admin_required
def admin_activity_logs():
    logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).all()
    return render_template("admin/system/admin_activity_logs.jinja", logs=logs)

@app.route("/admin/manage_semesters", methods=["GET", "POST"])
@login_required
@admin_required
def manage_semesters():
    if request.method == "POST":
        start = datetime.strptime(request.form.get("start_date"), '%Y-%m-%d').date()
        end = datetime.strptime(request.form.get("end_date"), '%Y-%m-%d').date()
        s = Semester(
            name=request.form.get("name"),
            start_date=start, end_date=end,
            is_active=bool(request.form.get("is_active"))
        )
        db.session.add(s)
        db.session.commit()
        log_activity(f"Added semester: {s.name}")
        flash("Semester added successfully!", "success")
        return redirect(url_for("manage_semesters"))
    semesters = Semester.query.order_by(Semester.start_date.desc()).all()
    return render_template("admin/management/manage_semesters.jinja", semesters=semesters)

@app.route("/admin/manage_exams")
@login_required
@admin_required
def manage_exams():
    exams = Exam.query.order_by(Exam.date.desc()).all()
    today = datetime.now().date()
    return render_template("admin/management/manage_exams.jinja", exams=exams, today=today)

@app.route("/admin/manage_classrooms", methods=["GET", "POST"])
@login_required
@admin_required
def manage_classrooms():
    if request.method == "POST":
        c = Classroom(
            room_number=request.form.get("room_number"),
            building=request.form.get("building"),
            capacity=int(request.form.get("capacity"))
        )
        db.session.add(c)
        db.session.commit()
        log_activity(f"Added classroom: {c.room_number}")
        flash("Classroom added successfully!", "success")
        return redirect(url_for("manage_classrooms"))
    classrooms = Classroom.query.all()
    return render_template("admin/management/manage_classrooms.jinja", classrooms=classrooms)

# --- New Teacher Features ---
@app.route("/teacher/timetable")
@login_required
@teacher_required
def teacher_timetable():
    teacher = Teacher.query.filter_by(user_id=session["user_id"]).first()
    timetables = Timetable.query.filter_by(teacher_id=teacher.id).all() if teacher else []
    return render_template("teacher/core/teacher_timetable.jinja", timetables=timetables)

@app.route("/teacher/notifications")
@login_required
@teacher_required
def teacher_notifications():
    notifications = Notification.query.filter(
        (Notification.target_role == "all") | (Notification.target_role == "teacher")
    ).order_by(Notification.created_at.desc()).all()
    return render_template("teacher/communication/teacher_notifications.jinja", notifications=notifications)

@app.route("/teacher/assignment_upload", methods=["GET", "POST"])
@login_required
@teacher_required
def assignment_upload():
    teacher = Teacher.query.filter_by(user_id=session["user_id"]).first()
    if request.method == "POST" and teacher:
        due = datetime.strptime(request.form.get("due_date"), '%Y-%m-%d').date()
        a = Assignment(
            title=request.form.get("title"),
            description=request.form.get("description"),
            course_id=request.form.get("course_id"),
            teacher_id=teacher.id,
            due_date=due
        )
        db.session.add(a)
        db.session.commit()
        log_activity(f"Uploaded assignment: {a.title}")
        flash("Assignment uploaded successfully!", "success")
        return redirect(url_for("assignment_upload"))
    assignments = Assignment.query.filter_by(teacher_id=teacher.id).all() if teacher else []
    for a in assignments:
        a.submission_count = AssignmentSubmission.query.filter_by(assignment_id=a.id).count()
        a.course = Course.query.get(a.course_id)
    courses = Course.query.all()
    return render_template("teacher/communication/assignment_upload.jinja", assignments=assignments, courses=courses)

@app.route("/teacher/student_performance")
@login_required
@teacher_required
def student_performance():
    teacher = Teacher.query.filter_by(user_id=session["user_id"]).first()
    if teacher and teacher.department_id:
        students = Student.query.filter_by(department_id=teacher.department_id).all()
    else:
        students = Student.query.all()
    total = len(students)
    top_performers = sum(1 for s in students if s.marks >= 90)
    avg_marks = sum(s.marks for s in students) // total if total > 0 else 0
    avg_attendance = sum(s.attendance for s in students) // total if total > 0 else 0
    return render_template("teacher/academics/student_performance.jinja",
        students=students, top_performers=top_performers,
        avg_marks=avg_marks, avg_attendance=avg_attendance)

@app.route("/teacher/leave_request", methods=["GET", "POST"])
@login_required
@teacher_required
def leave_request():
    teacher = Teacher.query.filter_by(user_id=session["user_id"]).first()
    if request.method == "POST" and teacher:
        start = datetime.strptime(request.form.get("start_date"), '%Y-%m-%d').date()
        end = datetime.strptime(request.form.get("end_date"), '%Y-%m-%d').date()
        lr = LeaveRequest(
            teacher_id=teacher.id,
            reason=request.form.get("reason"),
            start_date=start, end_date=end
        )
        db.session.add(lr)
        db.session.commit()
        log_activity("Submitted leave request")
        flash("Leave request submitted!", "success")
        return redirect(url_for("leave_request"))
    leave_requests = LeaveRequest.query.filter_by(teacher_id=teacher.id).order_by(LeaveRequest.start_date.desc()).all() if teacher else []
    return render_template("teacher/core/leave_request.jinja", leave_requests=leave_requests)

# --- New Student Features ---
@app.route("/user/attendance_history")
@login_required
def attendance_history():
    my_record = Student.query.filter_by(user_id=session.get("user_id")).first()
    attendance_records = DailyAttendance.query.filter_by(student_id=my_record.id).order_by(DailyAttendance.date.desc()).all() if my_record else []
    return render_template("user/academics/attendance_history.jinja",
        attendance_records=attendance_records, my_record=my_record)

@app.route("/user/marks_history")
@login_required
def marks_history():
    my_record = Student.query.filter_by(user_id=session.get("user_id")).first()
    marks = Mark.query.filter_by(student_id=my_record.id).all() if my_record else []
    return render_template("user/academics/marks_history.jinja", marks=marks)

@app.route("/user/download_reports")
@login_required
def download_reports():
    my_record = Student.query.filter_by(user_id=session.get("user_id")).first()
    report_type = request.args.get("type")
    
    if report_type == "attendance" and my_record:
        records = DailyAttendance.query.filter_by(student_id=my_record.id).order_by(DailyAttendance.date.desc()).all()
        si = StringIO()
        cw = csv.writer(si)
        cw.writerow(["Date", "Day", "Status"])
        for r in records:
            cw.writerow([r.date.strftime('%Y-%m-%d'), r.date.strftime('%A'), r.status])
        output = make_response(si.getvalue())
        output.headers["Content-Disposition"] = f"attachment; filename={my_record.name}_attendance_report.csv"
        output.headers["Content-type"] = "text/csv"
        log_activity("Downloaded attendance report")
        return output
        
    elif report_type == "marks" and my_record:
        marks = Mark.query.filter_by(student_id=my_record.id).all()
        si = StringIO()
        cw = csv.writer(si)
        cw.writerow(["Exam", "Subject", "Obtained Marks", "Max Marks", "Percentage"])
        for m in marks:
            pct = int((m.marks_obtained / m.max_marks) * 100)
            cw.writerow([m.exam.name if m.exam else "", m.subject.name if m.subject else "", m.marks_obtained, m.max_marks, f"{pct}%"])
        output = make_response(si.getvalue())
        output.headers["Content-Disposition"] = f"attachment; filename={my_record.name}_marks_report.csv"
        output.headers["Content-type"] = "text/csv"
        log_activity("Downloaded marks report")
        return output

    return render_template("user/administrative/download_reports.jinja", my_record=my_record)

@app.route("/user/id_card")
@login_required
def user_student_id_card():
    my_record = Student.query.filter_by(user_id=session.get("user_id")).first()
    if not my_record:
        flash("No student record found linked to your account.", "error")
        return redirect(url_for("user_dashboard"))
    return render_template("user/administrative/student_id_card.jinja", student=my_record)

@app.route("/user/notifications")
@login_required
def student_notifications():
    notifications = Notification.query.filter(
        (Notification.target_role == "all") | (Notification.target_role == "user")
    ).order_by(Notification.created_at.desc()).all()
    return render_template("user/core/student_notifications.jinja", notifications=notifications)

@app.route("/user/assignment_submission", methods=["GET", "POST"])
@login_required
def assignment_submission():
    my_record = Student.query.filter_by(user_id=session.get("user_id")).first()
    if request.method == "POST" and my_record:
        sub = AssignmentSubmission(
            assignment_id=request.form.get("assignment_id"),
            student_id=my_record.id,
            content=request.form.get("content")
        )
        db.session.add(sub)
        db.session.commit()
        log_activity("Submitted an assignment")
        flash("Assignment submitted successfully!", "success")
        return redirect(url_for("assignment_submission"))
    assignments = []
    if my_record and my_record.course_id:
        all_assignments = Assignment.query.filter_by(course_id=my_record.course_id).all()
        for a in all_assignments:
            a.is_submitted = AssignmentSubmission.query.filter_by(
                assignment_id=a.id, student_id=my_record.id).first() is not None
            a.is_overdue = a.due_date < datetime.now().date() and not a.is_submitted
            assignments.append(a)
    return render_template("user/academics/assignment_submission.jinja", assignments=assignments)

@app.route("/user/fee_status")
@login_required
def fee_status():
    my_record = Student.query.filter_by(user_id=session.get("user_id")).first()
    fees = Fee.query.filter_by(student_id=my_record.id).all() if my_record else []
    total_due = sum(f.amount_due for f in fees)
    total_paid = sum(f.amount_paid for f in fees)
    return render_template("user/administrative/fee_status.jinja",
        fees=fees, total_due=total_due, total_paid=total_paid)

@app.route("/user/achievement_badges")
@login_required
def achievement_badges():
    my_record = Student.query.filter_by(user_id=session.get("user_id")).first()
    badges = Badge.query.filter_by(student_id=my_record.id).all() if my_record else []
    return render_template("user/core/achievement_badges.jinja", badges=badges)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)


from app import app, db, User, Student, ActivityLog, Department, Course, Teacher, Subject, Exam, Timetable, LinkRequest, Notification, Semester, Classroom, LeaveRequest, Assignment, AssignmentSubmission, Fee, Badge
from werkzeug.security import generate_password_hash

def init_db():
    with app.app_context():
        # Drop and recreate for a clean slate
        db.drop_all()
        db.create_all()

        # Add Departments
        cs_dept = Department(name="Computer Science", code="CS")
        it_dept = Department(name="Information Technology", code="IT")
        ec_dept = Department(name="Electronics", code="EC")
        db.session.add_all([cs_dept, it_dept, ec_dept])
        db.session.commit()

        # Add Courses
        mca = Course(name="MCA", department_id=cs_dept.id)
        btech_cs = Course(name="B.Tech CS", department_id=cs_dept.id)
        btech_it = Course(name="B.Tech IT", department_id=it_dept.id)
        db.session.add_all([mca, btech_cs, btech_it])
        db.session.commit()

        # Add Admin User
        admin = User(
            username="admin",
            email="admin@edutrack.com",
            password=generate_password_hash("admin123"),
            role="admin",
            bio="System Administrator with full access.",
        )
        db.session.add(admin)

        # Add a Teacher User
        teacher_user = User(
            username="Mr. Sharma",
            email="sharma@edutrack.com",
            password=generate_password_hash("teacher123"),
            role="teacher",
            bio="Senior Lecturer in Computer Science.",
        )
        db.session.add(teacher_user)
        db.session.commit()

        # Add Teacher Record
        t1 = Teacher(name="Mr. Sharma", subject="Data Structures", department_id=cs_dept.id, user_id=teacher_user.id)
        db.session.add(t1)

        # Add a Student User (linked)
        student_user = User(
            username="Shruti",
            email="shruti@student.com",
            password=generate_password_hash("student123"),
            role="user",
            bio="MCA Student interested in Data Science.",
        )
        db.session.add(student_user)
        db.session.commit()

        # Add Sample Students
        students = [
            Student(
                name="Aarav Sharma",
                course_id=mca.id,
                department_id=cs_dept.id,
                year="3rd Year",
                contact_no="9876543210",
                marks=92,
                attendance=85,
            ),
            Student(
                name="Isha Gupta",
                course_id=btech_it.id,
                department_id=it_dept.id,
                year="2nd Year",
                contact_no="9876543211",
                marks=88,
                attendance=90,
            ),
            Student(
                name="Rahul Verma",
                course_id=mca.id,
                department_id=cs_dept.id,
                year="1st Year",
                contact_no="9876543212",
                marks=45,
                attendance=65,
            ),
            Student(
                name="Sneha Reddy",
                course_id=btech_cs.id,
                department_id=cs_dept.id,
                year="4th Year",
                contact_no="9876543213",
                marks=95,
                attendance=98,
            ),
            Student(
                name="Shruti Gupta",
                course_id=mca.id,
                department_id=cs_dept.id,
                year="2nd Year",
                contact_no="9876543214",
                marks=90,
                attendance=95,
                user_id=student_user.id,
            ),
        ]

        for student in students:
            db.session.add(student)
        db.session.commit()

        # Phase 2: Add Subjects
        sub1 = Subject(name="Data Structures", code="CS301", course_id=mca.id)
        sub2 = Subject(name="Operating Systems", code="CS302", course_id=mca.id)
        db.session.add_all([sub1, sub2])
        db.session.commit()

        # Phase 2: Add Exams
        import datetime
        exam1 = Exam(name="Mid-Term 2026", date=datetime.date(2026, 10, 15))
        db.session.add(exam1)
        db.session.commit()

        # Phase 2: Add Timetable
        tt1 = Timetable(
            course_id=mca.id,
            subject_id=sub1.id,
            teacher_id=t1.id,
            day_of_week="Monday",
            start_time="09:00",
            end_time="10:30"
        )
        db.session.add(tt1)
        db.session.commit()

        # Add some initial logs
        logs = [
            ActivityLog(
                user_id=admin.id,
                username=admin.username,
                action="Initialized ERP System Database",
            ),
        ]
        db.session.add_all(logs)
        db.session.commit()
        print("Database initialized with Phase 1 ERP features!")

if __name__ == "__main__":
    init_db()

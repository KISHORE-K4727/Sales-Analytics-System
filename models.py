from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)


class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    college = db.Column(db.String(150))
    degree = db.Column(db.String(100))
    branch = db.Column(db.String(100))
    year = db.Column(db.String(20))
    career_interest = db.Column(db.String(100))
    cgpa = db.Column(db.String(20))
    resume_link = db.Column(db.String(255))
    projects = db.Column(db.Text)

    skills = db.relationship("Skill", backref="student", cascade="all, delete-orphan")
    certifications = db.relationship(
        "Certification",
        backref="student",
        cascade="all, delete-orphan",
    )
    applications = db.relationship(
        "Application",
        backref="student",
        cascade="all, delete-orphan",
    )


class Skill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    skill_name = db.Column(db.String(100), nullable=False)
    proficiency_level = db.Column(db.String(50))


class Certification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    certificate_name = db.Column(db.String(150), nullable=False)
    platform = db.Column(db.String(100))
    completion_date = db.Column(db.String(30))


class Company(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(120))
    hr_name = db.Column(db.String(100))
    phone = db.Column(db.String(30))
    website = db.Column(db.String(150))
    registration_number = db.Column(db.String(100))
    password = db.Column(db.String(255))
    status = db.Column(db.String(30), default="Pending Approval")
    industry = db.Column(db.String(100))
    location = db.Column(db.String(100))
    contact_email = db.Column(db.String(120))

    internships = db.relationship("Internship", backref="company_account")


class Internship(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("company.id"))
    title = db.Column(db.String(150), nullable=False)
    company = db.Column(db.String(150), nullable=False)
    domain = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    duration = db.Column(db.String(80))
    stipend = db.Column(db.String(80))
    eligibility_cgpa = db.Column(db.String(20))
    required_skills = db.Column(db.Text, nullable=False)
    required_certifications = db.Column(db.Text)
    last_date = db.Column(db.String(30))
    openings = db.Column(db.String(20))
    description = db.Column(db.Text)

    applications = db.relationship("Application", backref="internship")


class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    internship_id = db.Column(db.Integer, db.ForeignKey("internship.id"), nullable=False)
    status = db.Column(db.String(50), default="Applied")
    applied_date = db.Column(db.String(30))
    interview_mode = db.Column(db.String(30))
    interview_link = db.Column(db.String(255))
    interview_date = db.Column(db.String(50))
    interview_time = db.Column(db.String(50))
    interview_venue = db.Column(db.String(255))


class Career(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    required_skills = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text)

from datetime import datetime

from flask import Flask, flash, redirect, render_template, request, session, url_for
from sqlalchemy import text
from werkzeug.security import check_password_hash, generate_password_hash

from models import (
    Admin,
    Application,
    Career,
    Certification,
    Company,
    Internship,
    Skill,
    Student,
    db,
)


app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


def current_student():
    student_id = session.get("student_id")
    if not student_id:
        return None
    return Student.query.get(student_id)


def current_company():
    company_id = session.get("company_id")
    if not company_id:
        return None
    return Company.query.get(company_id)


def login_required():
    if "student_id" not in session:
        flash("Please login first.", "error")
        return redirect(url_for("login"))
    return None


def company_required():
    if "company_id" not in session:
        flash("Please login as company HR first.", "error")
        return redirect(url_for("company_login"))
    return None


def admin_required():
    if "admin_id" not in session:
        flash("Please login as admin first.", "error")
        return redirect(url_for("admin_login"))
    return None


def ensure_column(table_name, column_name, column_definition):
    columns = db.session.execute(text(f"PRAGMA table_info({table_name})")).fetchall()
    existing_columns = {column[1] for column in columns}
    if column_name not in existing_columns:
        db.session.execute(
            text(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_definition}")
        )
        db.session.commit()


def ensure_schema_updates():
    ensure_column("student", "cgpa", "VARCHAR(20)")
    ensure_column("student", "resume_link", "VARCHAR(255)")
    ensure_column("student", "projects", "TEXT")

    ensure_column("company", "email", "VARCHAR(120)")
    ensure_column("company", "hr_name", "VARCHAR(100)")
    ensure_column("company", "phone", "VARCHAR(30)")
    ensure_column("company", "website", "VARCHAR(150)")
    ensure_column("company", "registration_number", "VARCHAR(100)")
    ensure_column("company", "password", "VARCHAR(255)")
    ensure_column("company", "status", "VARCHAR(30)")

    ensure_column("internship", "company_id", "INTEGER")
    ensure_column("internship", "duration", "VARCHAR(80)")
    ensure_column("internship", "stipend", "VARCHAR(80)")
    ensure_column("internship", "eligibility_cgpa", "VARCHAR(20)")
    ensure_column("internship", "required_certifications", "TEXT")
    ensure_column("internship", "last_date", "VARCHAR(30)")
    ensure_column("internship", "openings", "VARCHAR(20)")

    ensure_column("application", "interview_mode", "VARCHAR(30)")
    ensure_column("application", "interview_link", "VARCHAR(255)")
    ensure_column("application", "interview_date", "VARCHAR(50)")
    ensure_column("application", "interview_time", "VARCHAR(50)")
    ensure_column("application", "interview_venue", "VARCHAR(255)")


def seed_admin():
    if Admin.query.filter_by(username="admin").first():
        return

    admin = Admin(
        username="admin",
        password=generate_password_hash("admin123"),
    )
    db.session.add(admin)
    db.session.commit()


def remove_default_company_accounts():
    default_emails = {
        "hr@technova.com",
        "careers@insightmetrics.com",
        "talent@futureai.com",
    }
    default_registration_numbers = {"TECH-001", "INSIGHT-001", "AI-001"}

    for company in Company.query.all():
        if company.email in default_emails or company.registration_number in default_registration_numbers:
            db.session.delete(company)
    db.session.commit()


def seed_careers():
    if Career.query.count() > 0:
        return

    careers = [
        Career(
            title="Python Developer",
            required_skills="python, flask, sql, html, css",
            description="Build web applications and backend services using Python.",
        ),
        Career(
            title="Data Analyst",
            required_skills="python, excel, sql, statistics, power bi",
            description="Analyze data and prepare business reports and dashboards.",
        ),
        Career(
            title="AI/ML Engineer",
            required_skills="python, machine learning, pandas, numpy, scikit-learn",
            description="Create and test machine learning models.",
        ),
    ]
    db.session.add_all(careers)
    db.session.commit()


def remove_default_internships():
    default_titles = {
        "Python Developer Intern",
        "Data Analyst Intern",
        "AI/ML Intern",
        "Web Developer Intern",
    }
    default_companies = {
        "TechNova Solutions",
        "Insight Metrics",
        "FutureAI Labs",
        "PixelCraft Studio",
    }

    for internship in Internship.query.all():
        if (
            internship.company_id is None
            and internship.title in default_titles
            and internship.company in default_companies
        ):
            Application.query.filter_by(internship_id=internship.id).delete()
            db.session.delete(internship)
    db.session.commit()


def split_skills(value):
    if not value:
        return []
    return [skill.strip().lower() for skill in value.split(",") if skill.strip()]


def match_result_for_internship(student, internship):
    student_skills = {
        skill.skill_name.lower()
        for skill in Skill.query.filter_by(student_id=student.id).all()
    }
    required_skills = set(split_skills(internship.required_skills))
    matched_skills = student_skills.intersection(required_skills)
    missing_skills = required_skills.difference(student_skills)
    score = 0
    if required_skills:
        score = round((len(matched_skills) / len(required_skills)) * 100)

    return {
        "score": score,
        "matched_skills": sorted(matched_skills),
        "missing_skills": sorted(missing_skills),
    }


def recommendation_results_for_student(student):
    student_skills = {
        skill.skill_name.lower()
        for skill in Skill.query.filter_by(student_id=student.id).all()
    }

    results = []
    for internship in Internship.query.all():
        match_result = match_result_for_internship(student, internship)

        results.append(
            {
                "internship": internship,
                "score": match_result["score"],
                "matched_skills": match_result["matched_skills"],
                "missing_skills": match_result["missing_skills"],
            }
        )

    results.sort(key=lambda item: item["score"], reverse=True)
    return results


def career_gap_results_for_student(student):
    student_skills = {
        skill.skill_name.lower()
        for skill in Skill.query.filter_by(student_id=student.id).all()
    }

    results = []
    for career in Career.query.all():
        required_skills = set(split_skills(career.required_skills))
        matched_skills = student_skills.intersection(required_skills)
        missing_skills = required_skills.difference(student_skills)
        score = 0
        if required_skills:
            score = round((len(matched_skills) / len(required_skills)) * 100)

        results.append(
            {
                "student": student,
                "career": career,
                "score": score,
                "matched_skills": sorted(matched_skills),
                "missing_skills": sorted(missing_skills),
            }
        )

    results.sort(key=lambda item: item["score"], reverse=True)
    return results


@app.route("/")
def home():
    if "student_id" in session:
        return redirect(url_for("dashboard"))
    if "company_id" in session:
        return redirect(url_for("company_dashboard"))
    if "admin_id" in session:
        return redirect(url_for("admin_dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("All fields are required.", "error")
            return redirect(url_for("register"))

        existing_student = Student.query.filter_by(email=email).first()
        if existing_student:
            flash("Email is already registered.", "error")
            return redirect(url_for("register"))

        student = Student(
            name=name,
            email=email,
            password=generate_password_hash(password),
        )
        db.session.add(student)
        db.session.commit()

        flash("Registration successful. Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        student = Student.query.filter_by(email=email).first()
        if not student or not check_password_hash(student.password, password):
            flash("Invalid email or password.", "error")
            return redirect(url_for("login"))

        session["student_id"] = student.id
        flash("Login successful.", "success")
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


@app.route("/company/register", methods=["GET", "POST"])
def company_register():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        existing_company = Company.query.filter_by(email=email).first()
        if existing_company:
            flash("Company email is already registered.", "error")
            return redirect(url_for("company_register"))

        company = Company(
            name=request.form.get("name", "").strip(),
            email=email,
            hr_name=request.form.get("hr_name", "").strip(),
            phone=request.form.get("phone", "").strip(),
            website=request.form.get("website", "").strip(),
            registration_number=request.form.get("registration_number", "").strip(),
            password=generate_password_hash(request.form.get("password", "")),
            status="Pending Approval",
            contact_email=email,
        )
        if not company.name or not company.email or not request.form.get("password"):
            flash("Company name, email, and password are required.", "error")
            return redirect(url_for("company_register"))

        db.session.add(company)
        db.session.commit()
        flash("Company registration submitted. Wait for admin approval.", "success")
        return redirect(url_for("company_login"))

    return render_template("company_register.html")


@app.route("/company/login", methods=["GET", "POST"])
def company_login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        company = Company.query.filter_by(email=email).first()

        if not company or not company.password or not check_password_hash(company.password, password):
            flash("Invalid company email or password.", "error")
            return redirect(url_for("company_login"))

        if company.status != "Approved":
            flash("Your company account is waiting for admin approval.", "error")
            return redirect(url_for("company_login"))

        session.clear()
        session["company_id"] = company.id
        flash("Company login successful.", "success")
        return redirect(url_for("company_dashboard"))

    return render_template("company_login.html")


@app.route("/company/logout")
def company_logout():
    session.clear()
    flash("Company logged out.", "success")
    return redirect(url_for("company_login"))


@app.route("/company/dashboard")
def company_dashboard():
    auth_redirect = company_required()
    if auth_redirect:
        return auth_redirect

    company = current_company()
    internships_list = Internship.query.filter_by(company_id=company.id).all()
    internship_ids = [internship.id for internship in internships_list]
    applications_count = 0
    if internship_ids:
        applications_count = Application.query.filter(
            Application.internship_id.in_(internship_ids)
        ).count()

    stats = {
        "internships": len(internships_list),
        "applications": applications_count,
        "shortlisted": Application.query.filter(
            Application.internship_id.in_(internship_ids),
            Application.status == "Shortlisted",
        ).count()
        if internship_ids
        else 0,
        "selected": Application.query.filter(
            Application.internship_id.in_(internship_ids),
            Application.status == "Selected",
        ).count()
        if internship_ids
        else 0,
    }
    return render_template("company_dashboard.html", company=company, stats=stats)


@app.route("/company/internships/create", methods=["GET", "POST"])
def company_create_internship():
    auth_redirect = company_required()
    if auth_redirect:
        return auth_redirect

    company = current_company()
    if request.method == "POST":
        internship = Internship(
            company_id=company.id,
            title=request.form.get("role", "").strip(),
            company=company.name,
            domain=request.form.get("domain", "").strip(),
            location=request.form.get("location", "").strip(),
            duration=request.form.get("duration", "").strip(),
            stipend=request.form.get("stipend", "").strip(),
            eligibility_cgpa=request.form.get("eligibility_cgpa", "").strip(),
            required_skills=request.form.get("required_skills", "").strip(),
            required_certifications=request.form.get("required_certifications", "").strip(),
            last_date=request.form.get("last_date", "").strip(),
            openings=request.form.get("openings", "").strip(),
            description=request.form.get("description", "").strip(),
        )
        if internship.title and internship.required_skills:
            db.session.add(internship)
            db.session.commit()
            flash("Internship created successfully.", "success")
            return redirect(url_for("company_internships"))

        flash("Role and required skills are required.", "error")

    return render_template("company_create_internship.html", company=company)


@app.route("/company/internships")
def company_internships():
    auth_redirect = company_required()
    if auth_redirect:
        return auth_redirect

    company = current_company()
    internships_list = Internship.query.filter_by(company_id=company.id).all()
    return render_template(
        "company_internships.html",
        company=company,
        internships=internships_list,
    )


@app.route("/company/internships/<int:internship_id>/delete", methods=["POST"])
def company_delete_internship(internship_id):
    auth_redirect = company_required()
    if auth_redirect:
        return auth_redirect

    company = current_company()
    internship = Internship.query.filter_by(
        id=internship_id,
        company_id=company.id,
    ).first_or_404()

    Application.query.filter_by(internship_id=internship.id).delete()
    db.session.delete(internship)
    db.session.commit()

    flash("Internship deleted successfully.", "success")
    return redirect(url_for("company_internships"))


def company_applications_query(status=None):
    company = current_company()
    internships_list = Internship.query.filter_by(company_id=company.id).all()
    internship_ids = [internship.id for internship in internships_list]
    if not internship_ids:
        return []

    query = Application.query.filter(Application.internship_id.in_(internship_ids))
    if status:
        query = query.filter_by(status=status)
    return query.order_by(Application.applied_date.desc()).all()


@app.route("/company/applications", methods=["GET", "POST"])
def company_applications():
    auth_redirect = company_required()
    if auth_redirect:
        return auth_redirect

    if request.method == "POST":
        application = Application.query.get(request.form.get("application_id"))
        if application:
            action = request.form.get("action")
            if action == "Interview":
                application.status = "Interview"
                application.interview_mode = request.form.get("interview_mode", "").strip()
                application.interview_date = request.form.get("interview_date", "").strip()
                application.interview_time = request.form.get("interview_time", "").strip()
                application.interview_link = request.form.get("interview_link", "").strip()
                application.interview_venue = request.form.get("interview_venue", "").strip()
            else:
                application.status = action
                application.interview_mode = ""
                application.interview_date = ""
                application.interview_time = ""
                application.interview_link = ""
                application.interview_venue = ""
            db.session.commit()
            flash("Application updated.", "success")
        return redirect(url_for("company_applications"))

    applications_list = company_applications_query()
    scored_applications = []
    for application in applications_list:
        scored_applications.append(
            {
                "application": application,
                "match": match_result_for_internship(application.student, application.internship),
            }
        )
    return render_template("company_applications.html", scored_applications=scored_applications)


@app.route("/company/shortlisted")
def company_shortlisted():
    auth_redirect = company_required()
    if auth_redirect:
        return auth_redirect

    return render_template(
        "company_status_list.html",
        title="Shortlisted Students",
        applications=company_applications_query("Shortlisted"),
    )


@app.route("/company/interviews")
def company_interviews():
    auth_redirect = company_required()
    if auth_redirect:
        return auth_redirect

    return render_template(
        "company_status_list.html",
        title="Interviews",
        applications=company_applications_query("Interview"),
    )


@app.route("/company/selected")
def company_selected():
    auth_redirect = company_required()
    if auth_redirect:
        return auth_redirect

    return render_template(
        "company_status_list.html",
        title="Selected Students",
        applications=company_applications_query("Selected"),
    )


@app.route("/company/reports")
def company_reports():
    auth_redirect = company_required()
    if auth_redirect:
        return auth_redirect

    status_counts = {}
    for application in company_applications_query():
        status_counts[application.status] = status_counts.get(application.status, 0) + 1

    company = current_company()
    reports = {
        "internships": Internship.query.filter_by(company_id=company.id).count(),
        "applications": sum(status_counts.values()),
        "status_counts": status_counts,
    }
    return render_template("company_reports.html", reports=reports)


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        admin = Admin.query.filter_by(username=username).first()
        if not admin or not check_password_hash(admin.password, password):
            flash("Invalid admin username or password.", "error")
            return redirect(url_for("admin_login"))

        session.clear()
        session["admin_id"] = admin.id
        flash("Admin login successful.", "success")
        return redirect(url_for("admin_dashboard"))

    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.clear()
    flash("Admin logged out.", "success")
    return redirect(url_for("admin_login"))


@app.route("/admin/dashboard")
def admin_dashboard():
    auth_redirect = admin_required()
    if auth_redirect:
        return auth_redirect

    stats = {
        "students": Student.query.count(),
        "companies": Company.query.count(),
        "internships": Internship.query.count(),
        "applications": Application.query.count(),
        "skills": Skill.query.count(),
        "careers": Career.query.count(),
    }
    return render_template("admin_dashboard.html", stats=stats)


@app.route("/admin/students")
def admin_students():
    auth_redirect = admin_required()
    if auth_redirect:
        return auth_redirect

    students = Student.query.order_by(Student.name).all()
    return render_template("admin_students.html", students=students)


@app.route("/admin/companies")
def admin_companies():
    auth_redirect = admin_required()
    if auth_redirect:
        return auth_redirect

    companies = Company.query.order_by(Company.name).all()
    return render_template("admin_companies.html", companies=companies)


@app.route("/admin/companies/<int:company_id>/approve")
def admin_approve_company(company_id):
    auth_redirect = admin_required()
    if auth_redirect:
        return auth_redirect

    company = Company.query.get_or_404(company_id)
    company.status = "Approved"
    db.session.commit()
    flash("Company approved.", "success")
    return redirect(url_for("admin_companies"))


@app.route("/admin/internships")
def admin_internships():
    auth_redirect = admin_required()
    if auth_redirect:
        return auth_redirect

    internships_list = Internship.query.order_by(Internship.title).all()
    return render_template(
        "admin_internships.html",
        internships=internships_list,
    )


@app.route("/admin/skills", methods=["GET", "POST"])
def admin_skills():
    auth_redirect = admin_required()
    if auth_redirect:
        return auth_redirect

    if request.method == "POST":
        student_id = request.form.get("student_id")
        skill_names = split_skills(request.form.get("skill_name", "").strip())
        proficiency_level = request.form.get("proficiency_level", "").strip()
        if student_id and skill_names:
            for skill_name in skill_names:
                db.session.add(
                    Skill(
                        student_id=int(student_id),
                        skill_name=skill_name.title(),
                        proficiency_level=proficiency_level,
                    )
                )
            db.session.commit()
            flash("Skill added to student.", "success")
        return redirect(url_for("admin_skills"))

    students = Student.query.order_by(Student.name).all()
    skills = Skill.query.order_by(Skill.skill_name).all()
    return render_template("admin_skills.html", students=students, skills=skills)


@app.route("/admin/careers", methods=["GET", "POST"])
def admin_careers():
    auth_redirect = admin_required()
    if auth_redirect:
        return auth_redirect

    if request.method == "POST":
        career = Career(
            title=request.form.get("title", "").strip(),
            required_skills=request.form.get("required_skills", "").strip(),
            description=request.form.get("description", "").strip(),
        )
        if career.title and career.required_skills:
            db.session.add(career)
            db.session.commit()
            flash("Career path added.", "success")
        return redirect(url_for("admin_careers"))

    careers = Career.query.order_by(Career.title).all()
    return render_template("admin_careers.html", careers=careers)


@app.route("/admin/applications")
def admin_applications():
    auth_redirect = admin_required()
    if auth_redirect:
        return auth_redirect

    applications_list = Application.query.order_by(Application.applied_date.desc()).all()
    return render_template(
        "admin_applications.html",
        applications=applications_list,
    )


@app.route("/admin/recommendations")
def admin_recommendations():
    auth_redirect = admin_required()
    if auth_redirect:
        return auth_redirect

    students = Student.query.order_by(Student.name).all()
    student_results = []
    for student in students:
        results = recommendation_results_for_student(student)
        top_result = results[0] if results else None
        student_results.append({"student": student, "top_result": top_result})

    return render_template(
        "admin_recommendations.html",
        student_results=student_results,
    )


@app.route("/admin/skill-gap")
def admin_skill_gap():
    auth_redirect = admin_required()
    if auth_redirect:
        return auth_redirect

    students = Student.query.order_by(Student.name).all()
    gap_results = []
    for student in students:
        results = career_gap_results_for_student(student)
        if results:
            gap_results.append(results[0])

    return render_template("admin_skill_gap.html", gap_results=gap_results)


@app.route("/admin/reports")
def admin_reports():
    auth_redirect = admin_required()
    if auth_redirect:
        return auth_redirect

    status_counts = {}
    for application in Application.query.all():
        status_counts[application.status] = status_counts.get(application.status, 0) + 1

    reports = {
        "students": Student.query.count(),
        "companies": Company.query.count(),
        "internships": Internship.query.count(),
        "applications": Application.query.count(),
        "skills": Skill.query.count(),
        "careers": Career.query.count(),
        "status_counts": status_counts,
    }
    return render_template("admin_reports.html", reports=reports)


@app.route("/dashboard")
def dashboard():
    auth_redirect = login_required()
    if auth_redirect:
        return auth_redirect

    student = current_student()
    skills_count = Skill.query.filter_by(student_id=student.id).count()
    applications = Application.query.filter_by(student_id=student.id).all()
    internships_count = Internship.query.count()
    recommendation_results = recommendation_results_for_student(student)
    apply_now = [
        result
        for result in recommendation_results
        if result["score"] >= 60 and not result["missing_skills"]
    ]
    skill_development = [
        result
        for result in recommendation_results
        if result["missing_skills"]
    ][:5]

    return render_template(
        "dashboard.html",
        student=student,
        skills_count=skills_count,
        applications=applications,
        internships_count=internships_count,
        apply_now=apply_now[:5],
        skill_development=skill_development,
    )


@app.route("/profile", methods=["GET", "POST"])
def profile():
    auth_redirect = login_required()
    if auth_redirect:
        return auth_redirect

    student = current_student()

    if request.method == "POST":
        student.college = request.form.get("college", "").strip()
        student.degree = request.form.get("degree", "").strip()
        student.branch = request.form.get("branch", "").strip()
        student.year = request.form.get("year", "").strip()
        student.career_interest = request.form.get("career_interest", "").strip()
        student.cgpa = request.form.get("cgpa", "").strip()
        student.resume_link = request.form.get("resume_link", "").strip()
        student.projects = request.form.get("projects", "").strip()

        skill_names = request.form.get("skills", "").strip()
        certificate_name = request.form.get("certificate_name", "").strip()
        certificate_platform = request.form.get("certificate_platform", "").strip()

        Skill.query.filter_by(student_id=student.id).delete()
        for skill_name in split_skills(skill_names):
            db.session.add(Skill(student_id=student.id, skill_name=skill_name.title()))

        if certificate_name:
            db.session.add(
                Certification(
                    student_id=student.id,
                    certificate_name=certificate_name,
                    platform=certificate_platform,
                )
            )

        db.session.commit()
        flash("Profile updated successfully.", "success")
        return redirect(url_for("profile"))

    skills = Skill.query.filter_by(student_id=student.id).all()
    certifications = Certification.query.filter_by(student_id=student.id).all()
    skill_text = ", ".join(skill.skill_name for skill in skills)

    return render_template(
        "profile.html",
        student=student,
        skill_text=skill_text,
        certifications=certifications,
    )


@app.route("/internships")
def internships():
    auth_redirect = login_required()
    if auth_redirect:
        return auth_redirect

    all_internships = Internship.query.all()
    student = current_student()
    applied_ids = {
        application.internship_id
        for application in Application.query.filter_by(student_id=session["student_id"]).all()
    }
    match_results = {
        internship.id: match_result_for_internship(student, internship)
        for internship in all_internships
    }

    return render_template(
        "internships.html",
        internships=all_internships,
        applied_ids=applied_ids,
        match_results=match_results,
    )


@app.route("/apply/<int:internship_id>")
def apply_internship(internship_id):
    auth_redirect = login_required()
    if auth_redirect:
        return auth_redirect

    existing_application = Application.query.filter_by(
        student_id=session["student_id"],
        internship_id=internship_id,
    ).first()

    if existing_application:
        flash("You already applied for this internship.", "error")
        return redirect(url_for("internships"))

    application = Application(
        student_id=session["student_id"],
        internship_id=internship_id,
        status="Applied",
        applied_date=datetime.now().strftime("%Y-%m-%d"),
    )
    db.session.add(application)
    db.session.commit()

    flash("Application submitted.", "success")
    return redirect(url_for("applications"))


@app.route("/applications")
def applications():
    auth_redirect = login_required()
    if auth_redirect:
        return auth_redirect

    student_applications = Application.query.filter_by(student_id=session["student_id"]).all()
    return render_template("applications.html", applications=student_applications)


@app.route("/recommendations")
def recommendations():
    auth_redirect = login_required()
    if auth_redirect:
        return auth_redirect

    student = current_student()
    results = recommendation_results_for_student(student)

    return render_template(
        "recommendations.html",
        student=student,
        results=results,
    )


with app.app_context():
    db.create_all()
    ensure_schema_updates()
    seed_admin()
    remove_default_company_accounts()
    remove_default_internships()
    seed_careers()


if __name__ == "__main__":
    app.run(debug=True)

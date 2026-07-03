# 🚀 Internship Tracker System

## 📌 Overview

The **Internship Tracker System** is a web-based application developed using **Python (Flask)** that streamlines the internship management process for students, companies, and administrators.

The system enables students to discover internship opportunities, apply online, and track their application progress. Companies can publish internships, manage applications, and update recruitment stages. Administrators oversee the entire platform by managing users, internships, reports, and company approvals.

The application provides a simple, secure, and user-friendly interface with role-based access for Students, Companies, and Administrators.

---

# 🎯 Objectives

* Simplify internship application management.
* Provide a centralized platform for students and recruiters.
* Enable companies to efficiently manage internship recruitment.
* Help administrators monitor and manage the complete system.
* Improve transparency by allowing students to track application status.

---

# ✨ Features

## 👨‍🎓 Student Module

* Student Registration
* Secure Login
* Profile Management
* Skill Selection
* View Available Internships
* Search Internship Opportunities
* Apply for Internships
* Track Application Status
* View Recommended Internships
* Dashboard with Statistics
* Motivational Quotes on Login

---

## 🏢 Company Module

* Company Registration
* Company Login
* Admin Approval Before Access
* Create Internship Listings
* Edit Internship Details
* Delete Internship Listings
* View Applications
* Shortlist Candidates
* Schedule Interviews
* Select Candidates
* Generate Recruitment Reports

---

## 🛠️ Admin Module

* Secure Admin Login
* Dashboard Overview
* Manage Students
* Manage Companies
* Approve or Reject Company Registrations
* Manage Internship Listings
* View Applications
* Generate Reports
* Monitor Overall Platform Activity

---

# 📊 Application Workflow

1. Student creates an account.
2. Company registers on the platform.
3. Administrator approves the company registration.
4. Company publishes internship opportunities.
5. Students browse and apply for internships.
6. Company reviews applications.
7. Company shortlists candidates.
8. Interview schedules are managed.
9. Final candidate selection is completed.
10. Students can track every stage of their application.

---

# 🏗️ Technology Stack

### Frontend

* HTML5
* CSS3
* JavaScript
* Jinja2 Templates

### Backend

* Python
* Flask

### Database

* SQLite

### ORM

* SQLAlchemy

### Additional Libraries

* Flask
* OpenPyXL (CSV/Excel support if used)
* Werkzeug
* Jinja2

---

# 📂 Project Structure

```
Internship-Tracker/
│
├── static/
│   ├── style.css
│   ├── script.js
│   └── images/
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── profile.html
│   ├── internships.html
│   ├── applications.html
│   ├── admin/
│   └── company/
│
├── app.py
├── models.py
├── requirements.txt
├── README.md
└── database.db
```

---

# 🔐 User Roles

## Student

* Register
* Login
* Update Profile
* View Internships
* Apply
* Track Status

---

## Company

* Register
* Wait for Admin Approval
* Login
* Create Internship
* Manage Applications
* Shortlist Candidates
* Conduct Recruitment Process

---

## Administrator

* Login
* Approve Companies
* Manage Students
* Manage Companies
* Manage Internships
* View Reports

---

# 📈 Application Status Flow

```
Applied
    │
    ▼
Shortlisted
    │
    ▼
Interview Scheduled
    │
    ▼
Selected
```

---

# 🎨 User Interface Highlights

* Modern Responsive Design
* Professional Dashboard
* Gradient Theme
* Motivational Quotes
* Responsive Navigation Bar
* Interactive Forms
* Clean Tables
* Status Badges
* Flash Notifications

---

# 🔒 Security Features

* Password Authentication
* Role-Based Access Control
* Session Management
* Flash Message Notifications
* Company Approval Before Login

---

# 🚀 Installation

## Clone the Repository

```bash
git clone https://github.com/yourusername/internship-tracker.git
```

---

## Navigate to the Project

```bash
cd internship-tracker
```

---

## Create a Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux/macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Run the Application

```bash
python app.py
```

---

## Open in Browser

```
http://127.0.0.1:5000
```

---

# 📋 Requirements

* Python 3.10+
* Flask
* SQLite
* HTML5
* CSS3
* JavaScript

---

# 🌟 Future Enhancements

* Email Notifications
* Resume Upload
* AI-Based Internship Recommendations
* Skill Assessment Tests
* Company Ratings
* Student Certificates
* Calendar Integration
* Interview Reminders
* Admin Analytics Dashboard
* Dark Mode
* Mobile Application
* Multi-language Support

---

# 👨‍💻 Developed By

**KISHORE K**

Internship Tracker System

Python Flask Web Application

---

# 📄 License

This project is developed for educational and learning purposes. You may modify and extend it for academic or personal use.

---

# ⭐ Acknowledgements

* Flask Framework
* SQLAlchemy
* HTML5
* CSS3
* JavaScript
* Python Community
* Open Source Contributors

---

## 🎓 Empowering Students • Connecting Companies • Building Careers

# Smart Student Performance Analysis System

This is a Django web application for teachers and students to manage and analyze student performance. It provides a comprehensive set of tools for tracking grades, managing course materials, conducting exams, and gaining insights through data analytics.

## Main Features

* **Teacher Dashboard**: Overview of student performance and engagement metrics.
* **Student Dashboard**: Track personal academic progress across all courses.
* **Role-Based Login**: Distinct experiences and access levels for Teachers and Students.
* **Student CRUD**: Complete management of student profiles.
* **Student Account Creation**: Teachers can generate accounts for students to log in.
* **Multi-Course Enrollment**: Students can be enrolled in multiple courses.
* **Dynamic Analytics**: Visual breakdown of student performance and attendance using charts.
* **Smart Rule-Based Analysis**: Automated insights and academic recommendations for struggling students.
* **Lessons Management**: Upload and organize course materials and video links.
* **PDF Upload and Download**: Share resources securely.
* **Exams System**: Create and manage multiple-choice exams.
* **Auto-Correction**: Exams are automatically graded upon submission.
* **Exam Results and Feedback**: Students receive immediate scores and feedback.
* **Premium Dark UI**: A modern, clean, and consistent dark theme design system.

## Tech Stack

* Python
* Django
* SQLite
* HTML
* CSS
* Bootstrap 5
* Chart.js

## Project Structure

```text
smart_student_system/
├── accounts/
├── students/
├── analytics/
├── lessons/
├── exams/
├── templates/
├── static/
├── media/
├── manage.py
├── requirements.txt
└── README.md
```

## Installation and Run Commands

Use these commands for Windows PowerShell to set up and run the project locally:

```powershell
git clone https://github.com/sofi2s/smart-teacher.git
cd smart-teacher
git checkout Rev-1

python -m venv venv
.\venv\Scripts\activate

pip install -r requirements.txt

python manage.py makemigrations
python manage.py migrate

python manage.py createsuperuser

python manage.py runserver
```

Then open your browser and navigate to: http://127.0.0.1:8000/

## Optional Test Accounts

If test accounts are not included in the database, you can create them easily:

* Create a superuser using `python manage.py createsuperuser`.
* Log in as the superuser (Teacher role by default).
* Navigate to "Manage Students" and add a new student.
* In the student detail page, click "Manage Courses" to enroll them in courses and add performance data.
* If the student doesn't have an account, click "Create Account" on their profile to generate one so they can log in.

## How to Use

### Teacher:
* Login as teacher.
* Manage students (add, edit, delete).
* Create student accounts.
* Enroll students in multiple courses.
* Add lessons and upload PDFs.
* Create exams and add multiple-choice questions.
* View analytics and smart analysis rules.

### Student:
* Login using credentials created by the teacher.
* View own dashboard and performance averages.
* View enrolled courses and statuses.
* View lessons related to enrolled courses.
* Take exams.
* View results and feedback.

## Important Notes

* This project is for local development and academic use.
* SQLite is used for development purposes.
* Do not use default weak passwords in production.
* Uploaded media files and local databases are ignored by Git.

## Screenshots

Screenshots can be added later.

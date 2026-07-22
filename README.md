# ResumeIQ – AI Resume Screening Platform

ResumeIQ is a Django-based resume screening application designed to help recruiters and hiring teams quickly evaluate candidate fit against a job description. The platform combines text extraction, skill analysis, and deterministic feedback to provide a practical screening experience without introducing unnecessary complexity.

## Project Overview

ResumeIQ streamlines the hiring process by allowing users to:
- paste a job description,
- upload a resume in PDF, DOCX, or TXT format,
- analyze the candidate against the role,
- review match scores and screening insights,
- download a report for later review.

## Features

- Resume upload support for PDF, DOCX, and TXT files
- Job description-based screening workflow
- TF-IDF and cosine similarity scoring
- Skill matching and missing-skill detection
- Deterministic analysis feedback
- Downloadable screening report
- Contact form support
- Clean, modern web interface

## Tech Stack

- Python
- Django
- SQLite
- scikit-learn
- python-docx
- reportlab
- PyMuPDF

## Project Structure

```text
resume_screening_django_full_project/
├── manage.py
├── resume_screening_django/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── screening/
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   ├── views.py
│   ├── templates/
│   └── static/
├── db.sqlite3
└── README.md
```

## Installation

1. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Apply database migrations:
   ```bash
   python manage.py migrate
   ```

## How to Run

Run the development server:

```bash
python manage.py runserver
```

Then open:

```text
http://127.0.0.1:8000/
```

## Screenshots

Placeholder for screenshots of the application UI.

## Future Improvements

- Add authentication for recruiters and admins
- Improve NLP-based skill extraction
- Add advanced dashboard analytics
- Integrate with external ATS systems
- Support multi-language resume parsing

## License

This project is licensed under the MIT License.

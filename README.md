# SkillMirror — Complete Student Project

An end-to-end student project starter with a responsive violet/purple website and a Python Flask backend.

## Features
- Student profile and target job role
- Resume upload (PDF/DOCX) with basic text extraction and keyword skill detection
- Python fundamentals quiz and scoring
- Role-based skill-gap report
- Learning roadmap with completion tracking
- Progress summary
- SQLite database by default; optional MySQL

## Requirements
- Python 3.10+
- pip
- Optional: MySQL Server

## Run the project (Windows)
1. Extract this ZIP.
2. Open the `backend` folder in VS Code / terminal.
3. Create a virtual environment:
   `python -m venv venv`
4. Activate it:
   `venv\\Scripts\\activate`
5. Install packages:
   `pip install -r requirements.txt`
6. Start backend:
   `python run.py`
7. Open `frontend/index.html` in a browser.

The backend runs at `http://127.0.0.1:5000`. Keep its terminal running while using the website.

## Run on macOS/Linux
Inside `backend`:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python run.py
```
Then open `frontend/index.html`.

## First use
- Enter a student ID in the website (default: `student-1`).
- Save your profile.
- Add skills manually or upload a PDF/DOCX resume.
- Take the assessment.
- View the gap report and mark roadmap tasks complete.

## API endpoints
- `GET /api/health`
- `GET /api/roles`
- `GET /api/profile/<student_id>`
- `PUT /api/profile/<student_id>`
- `POST /api/resume/<student_id>` (multipart form-data key `file`)
- `POST /api/assessment/<student_id>`
- `GET /api/gaps/<student_id>`
- `GET /api/roadmap/<student_id>`
- `POST /api/roadmap/<student_id>/tasks/<task_id>`
- `GET /api/progress/<student_id>`

## Optional MySQL
Create a database:
```sql
CREATE DATABASE skillmirror;
```
Copy `backend/.env.example` to `backend/.env`, then set:
```env
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost/skillmirror
```
Restart Flask. SQLite is the default and requires no database setup.

## Important project limitations
This is a functional academic prototype, not a production-ready career platform:
- Resume skills are detected using keyword matching, not a trained AI model.
- The quiz is a small sample assessment.
- Role skill targets are illustrative, not verified employer requirements.
- No real login, password security, or per-user authorization is implemented. Student ID is only a demo identifier.
- Uploaded resumes are stored locally in `backend/uploads`.
- Before public deployment or real student use, add authentication, authorization, file scanning, secure storage, privacy controls, rate limiting, and validated job-role data.
"# SkillMirror" 
"# SkillMirror" 

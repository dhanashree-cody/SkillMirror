from pathlib import Path
import uuid
from flask import Blueprint, current_app, jsonify, request
from werkzeug.utils import secure_filename
from app import db
from app.models import Student, Assessment, RoadmapTask
from app.roles import ROLE_TARGETS, ROADMAP
from app.resume_utils import extract_text, find_skills

api = Blueprint("api", __name__, url_prefix="/api")
CORRECT = {"q1": "b", "q2": "b", "q3": "c", "q4": "a", "q5": "b"}

def get_student(sid):
    s = db.session.get(Student, sid)
    if s is None:
        s = Student(id=sid)
        db.session.add(s)
        db.session.commit()
    return s

def ensure_roadmap(sid):
    if not RoadmapTask.query.filter_by(student_id=sid).first():
        for title, desc in ROADMAP:
            db.session.add(RoadmapTask(student_id=sid, title=title, description=desc))
        db.session.commit()

@api.get("/health")
def health():
    return jsonify(status="ok", message="SkillMirror API is running")

@api.get("/roles")
def roles():
    return jsonify(roles=[{"name": n, "skill_targets": t} for n, t in ROLE_TARGETS.items()])

@api.get("/profile/<sid>")
def get_profile(sid):
    s = db.session.get(Student, sid)
    if not s:
        return jsonify(error="Profile not found"), 404
    return jsonify(id=s.id, name=s.name, degree=s.degree, email=s.email,
                   target_role=s.target_role, skills=s.skills or [],
                   resume_filename=s.resume_filename)

@api.put("/profile/<sid>")
def save_profile(sid):
    data = request.get_json(silent=True) or {}
    s = get_student(sid)
    role = data.get("target_role", s.target_role)
    if role not in ROLE_TARGETS:
        return jsonify(error="Unsupported target role"), 400
    s.name = str(data.get("name", s.name))[:120]
    s.degree = str(data.get("degree", s.degree))[:120]
    s.email = str(data.get("email", s.email))[:180]
    s.target_role = role
    if isinstance(data.get("skills"), list):
        s.skills = [str(x)[:60] for x in data["skills"][:50]]
    db.session.commit()
    return jsonify(message="Profile saved", student_id=s.id)

@api.post("/resume/<sid>")
def upload_resume(sid):
    if "file" not in request.files:
        return jsonify(error="Send the file using multipart form-data key 'file'"), 400
    f = request.files["file"]
    if not f.filename:
        return jsonify(error="No file selected"), 400
    original = secure_filename(f.filename)
    suffix = Path(original).suffix.lower()
    if suffix not in {".pdf", ".docx"}:
        return jsonify(error="Only PDF and DOCX files are supported"), 400
    stored = f"{uuid.uuid4().hex}{suffix}"
    path = Path(current_app.config["UPLOAD_FOLDER"]) / stored
    f.save(path)
    try:
        skills = find_skills(extract_text(str(path)))
    except Exception as exc:
        path.unlink(missing_ok=True)
        return jsonify(error=f"Could not read document: {exc}"), 400
    s = get_student(sid)
    s.resume_filename, s.skills = original, skills
    db.session.commit()
    return jsonify(filename=original, extracted_skills=skills,
                   note="Keyword extraction only; detected words do not prove skill proficiency.")

@api.post("/assessment/<sid>")
def assessment(sid):
    data = request.get_json(silent=True) or {}
    answers = data.get("answers")
    if not isinstance(answers, dict):
        return jsonify(error="Send an answers object"), 400
    correct = sum(answers.get(k) == v for k, v in CORRECT.items())
    score = round(correct / len(CORRECT) * 100)
    s = get_student(sid)
    targets = ROLE_TARGETS[s.target_role]
    skill_scores = {skill: max(20, min(100, score + (10 if i % 2 == 0 else -5)))
                    for i, skill in enumerate(targets)}
    db.session.add(Assessment(student_id=sid, score=score, answers=answers,
                              skill_scores=skill_scores))
    db.session.commit()
    return jsonify(score=score, correct=correct, total=5, skill_scores=skill_scores,
                   note="Illustrative scores derived from a five-question demo quiz.")

@api.get("/gaps/<sid>")
def gaps(sid):
    s = db.session.get(Student, sid)
    if not s:
        return jsonify(error="Profile not found"), 404
    a = Assessment.query.filter_by(student_id=sid).order_by(Assessment.created_at.desc()).first()
    if not a:
        return jsonify(error="Complete an assessment first"), 409
    rows = []
    for skill, target in ROLE_TARGETS[s.target_role].items():
        actual = (a.skill_scores or {}).get(skill, 0)
        rows.append({"skill": skill, "your_score": actual, "target": target,
                     "gap": max(0, target - actual)})
    return jsonify(target_role=s.target_role, gaps=rows,
                   note="Targets are illustrative prototype values.")

@api.get("/roadmap/<sid>")
def roadmap(sid):
    get_student(sid)
    ensure_roadmap(sid)
    tasks = RoadmapTask.query.filter_by(student_id=sid).all()
    return jsonify(tasks=[{"id": t.id, "title": t.title, "description": t.description,
                           "completed": t.completed} for t in tasks])

@api.post("/roadmap/<sid>/tasks/<int:task_id>")
def update_task(sid, task_id):
    task = RoadmapTask.query.filter_by(id=task_id, student_id=sid).first()
    if not task:
        return jsonify(error="Task not found"), 404
    task.completed = bool((request.get_json(silent=True) or {}).get("completed", True))
    db.session.commit()
    return jsonify(id=task.id, completed=task.completed)

@api.get("/progress/<sid>")
def progress(sid):
    assessments = Assessment.query.filter_by(student_id=sid).order_by(Assessment.created_at.desc()).all()
    tasks = RoadmapTask.query.filter_by(student_id=sid).all()
    return jsonify(latest_score=assessments[0].score if assessments else None,
                   assessment_count=len(assessments),
                   completed_tasks=sum(1 for t in tasks if t.completed),
                   total_tasks=len(tasks))

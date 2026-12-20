from datetime import datetime
from app import db

class Student(db.Model):
    id = db.Column(db.String(80), primary_key=True)
    name = db.Column(db.String(120), nullable=False, default="Student")
    degree = db.Column(db.String(120), default="")
    email = db.Column(db.String(180), default="")
    target_role = db.Column(db.String(80), nullable=False, default="Python Developer")
    skills = db.Column(db.JSON, default=list)
    resume_filename = db.Column(db.String(255), default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Assessment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(80), db.ForeignKey("student.id"), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    answers = db.Column(db.JSON, default=dict)
    skill_scores = db.Column(db.JSON, default=dict)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class RoadmapTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(80), db.ForeignKey("student.id"), nullable=False)
    title = db.Column(db.String(180), nullable=False)
    description = db.Column(db.Text, default="")
    completed = db.Column(db.Boolean, default=False)

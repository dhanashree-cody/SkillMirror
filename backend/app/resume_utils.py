from pathlib import Path
from docx import Document
from PyPDF2 import PdfReader

KEYWORDS = [
    "python", "java", "sql", "html", "css", "javascript", "react", "flask",
    "django", "mysql", "git", "github", "excel", "statistics", "data analysis",
    "machine learning", "c++", "problem solving", "oop", "communication"
]

def extract_text(path):
    suffix = Path(path).suffix.lower()
    if suffix == ".pdf":
        return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    if suffix == ".docx":
        return "\n".join(p.text for p in Document(path).paragraphs)
    raise ValueError("Only PDF and DOCX files are supported.")

def find_skills(text):
    lower = text.lower()
    return [skill for skill in KEYWORDS if skill in lower]

# api.py
from fastapi import FastAPI, Body
from pydantic import BaseModel

app = FastAPI(title="Resume Skills Extractor API")

KNOWN_SKILLS = [
    "Python", "FastAPI", "Django", "SQL", "PostgreSQL",
    "Pandas", "NumPy", "Machine Learning", "Data Analysis", "Git"
]


class Resume(BaseModel):
    resume_text: str


@app.post("/extract_skills")
def extract_skills(data: Resume):
    text = data.resume_text.lower()
    found = [skill for skill in KNOWN_SKILLS if skill.lower() in text]
    return {"skills": found}

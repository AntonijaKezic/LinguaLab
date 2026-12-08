from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from database import init_db, create_student, list_students, get_assessments, get_assessment_detail

app = FastAPI(
    title="LinguaLab API",
    version="1.0.0",
    description="Demonstracijski API za edukativnu platformu LinguaLab."
)
init_db()

class StudentCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    first_name: str = Field(min_length=1, max_length=60)
    last_name: str = Field(min_length=1, max_length=60)
    native_language: str = Field(default="hrvatski", max_length=60)

@app.get("/health")
def health():
    return {"status": "ok", "service": "lingualab-api", "version": "1.0.0"}

@app.get("/students")
def students():
    return list_students()

@app.post("/students", status_code=201)
def add_student(student: StudentCreate):
    try:
        student_id = create_student(student.first_name, student.last_name, student.native_language)
        return {"id": student_id, "message": "Profil je izrađen."}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

@app.get("/assessments")
def assessments(student_id: int | None = None):
    return get_assessments(student_id=student_id)

@app.get("/assessments/{session_id}")
def assessment_detail(session_id: int):
    result = get_assessment_detail(session_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Ispitivanje nije pronađeno.")
    return result

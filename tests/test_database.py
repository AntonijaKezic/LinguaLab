from database import init_db, create_student, save_assessment, get_assessments, get_assessment_detail
from exercises import get_tasks
from scoring import score_answers

def test_student_and_assessment_roundtrip(tmp_path, monkeypatch):
    import database
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    init_db()
    student_id = create_student("Ana", "Primjer", "hrvatski")
    tasks = get_tasks("Početna", ["Rimovanje"])
    answers = {task["id"]: task["answer"] for group in tasks.values() for task in group}
    result = score_answers(answers, tasks)
    session_id = save_assessment(student_id, result)
    assert get_assessments(student_id)[0]["id"] == session_id
    detail = get_assessment_detail(session_id)
    assert detail["session"]["student_id"] == student_id
    assert len(detail["answers"]) == 3


"""SQLite sloj za profile, ispitivanja i prilagođene logopedske testove."""

import json
import sqlite3
from pathlib import Path
from datetime import datetime


DB_PATH = Path(__file__).parent / "data" / "lingualab.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def init_db():
    """Kreira tablice i sigurno migrira postojeću bazu bez brisanja podataka."""
    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                native_language TEXT NOT NULL DEFAULT '',
                date_of_birth TEXT,
                created_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS assessment_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                total_score INTEGER NOT NULL,
                max_score INTEGER NOT NULL,
                percentage REAL NOT NULL,
                completed_at TEXT NOT NULL,
                custom_test_id INTEGER,
                assessment_label TEXT NOT NULL DEFAULT 'Ugrađeni test',
                FOREIGN KEY(student_id) REFERENCES students(id),
                FOREIGN KEY(custom_test_id) REFERENCES custom_tests(id) ON DELETE SET NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS category_scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                category TEXT NOT NULL,
                score INTEGER NOT NULL,
                max_score INTEGER NOT NULL,
                FOREIGN KEY(session_id) REFERENCES assessment_sessions(id) ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS assessment_answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                task_id TEXT NOT NULL,
                category TEXT NOT NULL,
                level TEXT NOT NULL DEFAULT '',
                prompt TEXT NOT NULL,
                selected_answer TEXT NOT NULL DEFAULT '',
                correct_answer TEXT NOT NULL,
                is_correct INTEGER NOT NULL,
                explanation TEXT NOT NULL DEFAULT '',
                FOREIGN KEY(session_id) REFERENCES assessment_sessions(id) ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS custom_tests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS custom_test_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_id INTEGER NOT NULL,
                position INTEGER NOT NULL,
                category TEXT NOT NULL,
                level TEXT NOT NULL DEFAULT 'Početna',
                task_type TEXT NOT NULL,
                prompt TEXT NOT NULL,
                payload TEXT NOT NULL,
                explanation TEXT NOT NULL DEFAULT '',
                points REAL NOT NULL DEFAULT 1,
                FOREIGN KEY(test_id) REFERENCES custom_tests(id) ON DELETE CASCADE
            )
        """)

        # Migracije postojećih instalacija.

        student_columns = {
            r["name"] for r in conn.execute(
                "PRAGMA table_info(students)"
            )
        }

        if "date_of_birth" not in student_columns:
            conn.execute(
                "ALTER TABLE students ADD COLUMN date_of_birth TEXT"
            )

        session_columns = {
            r["name"] for r in conn.execute(
                "PRAGMA table_info(assessment_sessions)"
            )
        }

        if "custom_test_id" not in session_columns:
            conn.execute(
                "ALTER TABLE assessment_sessions ADD COLUMN custom_test_id INTEGER"
            )

        if "assessment_label" not in session_columns:
            conn.execute("""
                ALTER TABLE assessment_sessions
                ADD COLUMN assessment_label TEXT NOT NULL DEFAULT 'Ugrađeni test'
            """)

        # Dodavanje stupaca za bodove i vrstu zadatka.
        # Postojeći podaci ostaju sačuvani.

        answer_columns = {
            r["name"] for r in conn.execute(
                "PRAGMA table_info(assessment_answers)"
            )
        }

        if "score" not in answer_columns:
            conn.execute("""
                ALTER TABLE assessment_answers
                ADD COLUMN score REAL NOT NULL DEFAULT 0
            """)

        if "max_score" not in answer_columns:
            conn.execute("""
                ALTER TABLE assessment_answers
                ADD COLUMN max_score REAL NOT NULL DEFAULT 1
            """)

        if "task_type" not in answer_columns:
            conn.execute("""
                ALTER TABLE assessment_answers
                ADD COLUMN task_type TEXT NOT NULL DEFAULT 'choice'
            """)

        # Indeksi za brže dohvaćanje podataka.

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_sessions_student
            ON assessment_sessions(student_id)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_answers_session
            ON assessment_answers(session_id)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_custom_tasks_test
            ON custom_test_tasks(test_id, position)
        """)


def create_student(first_name, last_name, native_language="", date_of_birth=None):
    first_name = first_name.strip()
    last_name = last_name.strip()

    if not first_name or not last_name:
        raise ValueError("Ime i prezime obavezni su podaci.")

    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO students(
                first_name, last_name, native_language,
                date_of_birth, created_at
            )
            VALUES(?,?,?,?,?)
            """,
            (
                first_name,
                last_name,
                (native_language or "").strip(),
                date_of_birth.isoformat()
                if hasattr(date_of_birth, "isoformat")
                else (date_of_birth or None),
                datetime.now().isoformat(timespec="seconds")
            )
        )

        return cur.lastrowid


def list_students():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                s.*,
                COUNT(a.id) AS assessment_count,
                MAX(a.completed_at) AS last_assessment
            FROM students s
            LEFT JOIN assessment_sessions a ON a.student_id = s.id
            GROUP BY s.id
            ORDER BY
                s.last_name COLLATE NOCASE,
                s.first_name COLLATE NOCASE
        """).fetchall()

        return [dict(row) for row in rows]


def create_custom_test(title, description, tasks):
    title = (title or "").strip()

    if not title:
        raise ValueError("Naziv testa je obavezan.")

    if not tasks:
        raise ValueError("Test mora sadržavati barem jedan zadatak.")

    now = datetime.now().isoformat(timespec="seconds")

    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO custom_tests(
                title, description, created_at, updated_at
            )
            VALUES(?,?,?,?)
            """,
            (title, (description or "").strip(), now, now)
        )

        test_id = cur.lastrowid

        for position, task in enumerate(tasks, 1):
            conn.execute("""
                INSERT INTO custom_test_tasks (
                    test_id, position, category, level,
                    task_type, prompt, payload, explanation, points
                )
                VALUES(?,?,?,?,?,?,?,?,?)
            """, (
                test_id,
                position,
                task["category"],
                task.get("level", "Početna"),
                task["type"],
                task["prompt"],
                json.dumps(task["payload"], ensure_ascii=False),
                task.get("explanation", ""),
                float(task.get("points", 1))
            ))

        return test_id


def update_custom_test(test_id, title, description, tasks):
    title = (title or "").strip()

    if not title or not tasks:
        raise ValueError("Test mora imati naziv i barem jedan zadatak.")

    now = datetime.now().isoformat(timespec="seconds")

    with get_connection() as conn:
        conn.execute(
            """
            UPDATE custom_tests
            SET title=?, description=?, updated_at=?
            WHERE id=?
            """,
            (title, (description or "").strip(), now, test_id)
        )

        conn.execute(
            "DELETE FROM custom_test_tasks WHERE test_id=?",
            (test_id,)
        )

        for position, task in enumerate(tasks, 1):
            conn.execute("""
                INSERT INTO custom_test_tasks (
                    test_id, position, category, level,
                    task_type, prompt, payload, explanation, points
                )
                VALUES(?,?,?,?,?,?,?,?,?)
            """, (
                test_id,
                position,
                task["category"],
                task.get("level", "Početna"),
                task["type"],
                task["prompt"],
                json.dumps(task["payload"], ensure_ascii=False),
                task.get("explanation", ""),
                float(task.get("points", 1))
            ))


def list_custom_tests():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                t.id,
                t.title,
                t.description,
                t.created_at,
                t.updated_at,
                COUNT(q.id) AS task_count
            FROM custom_tests t
            LEFT JOIN custom_test_tasks q ON q.test_id = t.id
            GROUP BY t.id
            ORDER BY t.updated_at DESC, t.id DESC
        """).fetchall()

        return [dict(r) for r in rows]


def get_custom_test(test_id):
    with get_connection() as conn:
        test = conn.execute(
            "SELECT * FROM custom_tests WHERE id=?",
            (test_id,)
        ).fetchone()

        if not test:
            return None

        rows = conn.execute(
            """
            SELECT *
            FROM custom_test_tasks
            WHERE test_id=?
            ORDER BY position, id
            """,
            (test_id,)
        ).fetchall()

        tasks = []

        for row in rows:
            item = dict(row)
            item["payload"] = json.loads(item["payload"])
            item["type"] = item.pop("task_type")
            tasks.append(item)

        return {**dict(test), "tasks": tasks}


def delete_custom_test(test_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM custom_tests WHERE id=?",
            (test_id,)
        )


def save_assessment(
    student_id,
    result,
    custom_test_id=None,
    assessment_label="Ugrađeni test"
):
    now = datetime.now().isoformat(timespec="seconds")

    with get_connection() as conn:

        cur = conn.execute("""
            INSERT INTO assessment_sessions (
                student_id,
                total_score,
                max_score,
                percentage,
                completed_at,
                custom_test_id,
                assessment_label
            )
            VALUES(?,?,?,?,?,?,?)
        """, (
            student_id,
            result["total_score"],
            result["max_score"],
            result["percentage"],
            now,
            custom_test_id,
            assessment_label
        ))

        session_id = cur.lastrowid

        # Spremanje rezultata po kategorijama.

        for category, values in result["by_category"].items():
            conn.execute(
                """
                INSERT INTO category_scores(
                    session_id, category, score, max_score
                )
                VALUES(?,?,?,?)
                """,
                (
                    session_id,
                    category,
                    values["score"],
                    values["max_score"]
                )
            )

        # Spremanje pojedinačnih odgovora i djelomičnih bodova.

        for answer in result.get("answers", []):
            conn.execute("""
                INSERT INTO assessment_answers (
                    session_id,
                    task_id,
                    category,
                    level,
                    prompt,
                    selected_answer,
                    correct_answer,
                    is_correct,
                    explanation,
                    score,
                    max_score,
                    task_type
                )
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?)
            """, (
                session_id,
                str(answer["task_id"]),
                answer["category"],
                answer.get("level", ""),
                answer["prompt"],
                answer.get("selected_answer", ""),
                str(answer.get("correct_answer", "")),
                int(answer["is_correct"]),
                answer.get("explanation", ""),
                float(answer.get("score", 0)),
                float(answer.get("max_score", 1)),
                answer.get("task_type", "choice")
            ))

        return session_id


def get_assessments(student_id=None, limit=None):
    query = """
        SELECT
            a.id,
            a.student_id,
            s.first_name || ' ' || s.last_name AS student_name,
            a.total_score,
            a.max_score,
            a.percentage,
            a.completed_at,
            COALESCE(a.assessment_label, 'Ugrađeni test') AS assessment_label
        FROM assessment_sessions a
        JOIN students s ON s.id = a.student_id
    """

    params = []

    if student_id is not None:
        query += " WHERE a.student_id=?"
        params.append(student_id)

    query += " ORDER BY a.completed_at DESC, a.id DESC"

    if limit is not None:
        query += " LIMIT ?"
        params.append(int(limit))

    with get_connection() as conn:
        return [
            dict(r) for r in conn.execute(query, params).fetchall()
        ]


def get_assessment_detail(session_id):
    with get_connection() as conn:

        session = conn.execute("""
            SELECT
                a.*,
                s.first_name || ' ' || s.last_name AS student_name
            FROM assessment_sessions a
            JOIN students s ON s.id = a.student_id
            WHERE a.id=?
        """, (session_id,)).fetchone()

        if not session:
            return None

        categories = conn.execute(
            """
            SELECT category, score, max_score
            FROM category_scores
            WHERE session_id=?
            ORDER BY id
            """,
            (session_id,)
        ).fetchall()

        answers = conn.execute("""
            SELECT
                task_id,
                category,
                level,
                prompt,
                selected_answer,
                correct_answer,
                is_correct,
                explanation,
                score,
                max_score,
                task_type
            FROM assessment_answers
            WHERE session_id=?
            ORDER BY id
        """, (session_id,)).fetchall()

        return {
            "session": dict(session),
            "categories": [dict(r) for r in categories],
            "answers": [dict(r) for r in answers]
        }


def get_student_progress(student_id):
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                id,
                total_score,
                max_score,
                percentage,
                completed_at
            FROM assessment_sessions
            WHERE student_id=?
            ORDER BY completed_at ASC, id ASC
        """, (student_id,)).fetchall()

        return [dict(r) for r in rows]


def get_student_assessments(student_id):
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                a.id,
                a.total_score,
                a.max_score,
                a.percentage,
                a.completed_at,
                c.category,
                c.score,
                c.max_score AS category_max
            FROM assessment_sessions a
            JOIN category_scores c ON c.session_id = a.id
            WHERE a.student_id=?
            ORDER BY a.completed_at DESC, c.id
        """, (student_id,)).fetchall()

        return [dict(r) for r in rows]

"""Bodovanje ugrađenih i korisnički izrađenih zadataka."""
import json
from exercises import EXERCISES


def _normalise(value):
    return " ".join(str(value or "").strip().casefold().split())


def score_answers(answers, tasks_by_category=None, manual_scores=None):
    """Boduje choice, text, matching i open zadatke.

    Za open zadatke manual_scores[task_id] treba biti broj bodova od 0 do task.points.
    """
    tasks_by_category = tasks_by_category or EXERCISES
    manual_scores = manual_scores or {}
    by_category = {}
    total = 0.0
    maximum = 0.0
    details = []

    for category, tasks in tasks_by_category.items():
        category_score = 0.0
        category_max = 0.0
        for task in tasks:
            task_id = str(task["id"])
            task_type = task.get("type", "choice")
            points = float(task.get("points", 1))
            selected = answers.get(task_id)
            payload = task.get("payload", {})

            if task_type == "choice":
                correct_value = task.get("answer", payload.get("answer", ""))
                correct = _normalise(selected) == _normalise(correct_value)
                earned = points if correct else 0.0
                correct_display = str(correct_value)

            elif task_type == "text":
                accepted = task.get("accepted_answers", payload.get("accepted_answers"))
                if accepted is None:
                    accepted = [task.get("answer", payload.get("answer", ""))]
                if isinstance(accepted, str):
                    accepted = [accepted]
                correct = _normalise(selected) in {_normalise(x) for x in accepted}
                earned = points if correct else 0.0
                correct_display = " / ".join(str(x) for x in accepted)

            elif task_type == "matching":
                pairs = payload.get("pairs", task.get("pairs", []))
                expected = {str(p["left"]): str(p["right"]) for p in pairs}
                submitted = selected if isinstance(selected, dict) else {}
                matched = sum(
                    _normalise(submitted.get(left)) == _normalise(right)
                    for left, right in expected.items()
                )
                correct = matched == len(expected) and bool(expected)
                earned = points * matched / max(len(expected), 1)
                correct_display = json.dumps(expected, ensure_ascii=False)

            elif task_type == "open":
                raw_score = manual_scores.get(task_id)
                if raw_score is None:
                    earned = 0.0
                    correct = False
                else:
                    earned = max(0.0, min(points, float(raw_score)))
                    correct = earned >= points
                correct_display = "Ručno vrednovanje logopeda"

            else:
                raise ValueError(f"Nepoznata vrsta zadatka: {task_type}")

            category_score += earned
            category_max += points
            details.append({
                "task_id": task_id,
                "category": category,
                "level": task.get("level", ""),
                "prompt": task["prompt"],
                "selected_answer": json.dumps(selected, ensure_ascii=False) if isinstance(selected, (dict, list)) else str(selected or ""),
                "correct_answer": correct_display,
                "is_correct": bool(correct),
                "explanation": task.get("explanation", ""),
                "score": earned,
                "max_score": points,
                "task_type": task_type,
            })

        by_category[category] = {
            "score": category_score,
            "max_score": category_max,
            "percentage": round(category_score / category_max * 100, 1) if category_max else 0.0,
        }
        total += category_score
        maximum += category_max

    return {
        "by_category": by_category,
        "total_score": total,
        "max_score": maximum,
        "percentage": round(total / maximum * 100, 1) if maximum else 0.0,
        "answers": details,
    }

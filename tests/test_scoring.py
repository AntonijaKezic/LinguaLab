from exercises import EXERCISES, get_tasks, CATEGORY_ORDER
from scoring import score_answers

def all_answers(tasks_by_category, correct=True):
    return {
        task["id"]: task["answer"] if correct else "__netocno__"
        for tasks in tasks_by_category.values()
        for task in tasks
    }

def test_all_correct_full_bank():
    result = score_answers(all_answers(EXERCISES), EXERCISES)
    assert result["total_score"] == 24
    assert result["max_score"] == 24
    assert result["percentage"] == 100.0

def test_all_wrong():
    result = score_answers(all_answers(EXERCISES, False), EXERCISES)
    assert result["total_score"] == 0
    assert result["percentage"] == 0.0

def test_category_maxima_add_up():
    result = score_answers(all_answers(EXERCISES), EXERCISES)
    assert sum(x["max_score"] for x in result["by_category"].values()) == result["max_score"]

def test_level_filter_returns_expected_tasks():
    tasks = get_tasks("Početna")
    assert all(task["level"] == "Početna" for group in tasks.values() for task in group)
    assert sum(map(len, tasks.values())) == 9

def test_category_filter():
    tasks = get_tasks("Sve razine", ["Rimovanje"])
    assert list(tasks) == ["Rimovanje"]
    assert len(tasks["Rimovanje"]) == 8

def test_details_are_saved_in_scoring_result():
    result = score_answers(all_answers(EXERCISES), EXERCISES)
    assert len(result["answers"]) == 24
    assert result["answers"][0]["is_correct"] is True

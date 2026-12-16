
from types import SimpleNamespace

from app.services.matching_engine import match_skills


def create_resume_skill(
    skill_id,
    name,
    normalized,
    category=None,
):
    return SimpleNamespace(
        id=skill_id,
        skill_name=name,
        normalized_name=normalized,
        category=category,
    )


def create_job_skill(
    skill_id,
    name,
    normalized,
    category=None,
    importance=2,
    skill_type="required",
):
    return SimpleNamespace(
        id=skill_id,
        skill_name=name,
        normalized_name=normalized,
        skill_category=category,
        importance=importance,
        skill_type=skill_type,
    )


def test_exact_matching():

    resume = [
        create_resume_skill(1, "Python", "python"),
        create_resume_skill(2, "Node.js", "node.js"),
    ]

    jobs = [
        create_job_skill(1, "Python", "Python"),
        create_job_skill(2, "Node.js", "Node.js"),
    ]

    result = match_skills(resume, jobs)

    assert result["exact_match_count"] == 2
    assert result["matched_count"] == 2
    assert result["missing_count"] == 0
    assert result["match_percentage"] == 100.0

    print("[PASS] Exact Matching")


def test_case_insensitive_matching():

    resume = [
        create_resume_skill(1, "Python", "python"),
    ]

    jobs = [
        create_job_skill(1, "Python", "Python"),
    ]

    result = match_skills(resume, jobs)

    assert result["exact_match_count"] == 1

    print("[PASS] Case Insensitive Matching")


def test_missing_skill():

    resume = [
        create_resume_skill(1, "Python", "python"),
    ]

    jobs = [
        create_job_skill(1, "Python", "Python"),
        create_job_skill(2, "Docker", "Docker"),
    ]

    result = match_skills(resume, jobs)

    assert result["matched_count"] == 1
    assert result["missing_count"] == 1
    assert result["missing_skills"][0]["skill_name"] == "Docker"

    print("[PASS] Missing Skill")


def test_weighted_scoring():

    resume = [
        create_resume_skill(1, "Python", "python"),
    ]

    jobs = [
        create_job_skill(1, "Python", "Python", importance=2),
        create_job_skill(2, "Docker", "Docker", importance=2),
        create_job_skill(3, "Redis", "Redis", importance=1),
    ]

    result = match_skills(resume, jobs)

    assert result["match_percentage"] == 40.0

    print("[PASS] Weighted Scoring")


if __name__ == "__main__":
    test_exact_matching()
    test_case_insensitive_matching()
    test_missing_skill()
    test_weighted_scoring()

    print("\nAll tests passed!")

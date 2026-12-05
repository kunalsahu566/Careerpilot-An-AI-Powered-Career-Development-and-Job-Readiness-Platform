"""
Career Readiness Score: a weighted composite of signals we have about the
student. The weights are documented here so it's never a mystery number.

Current weights (sum to 100):
  - Skills Match (from skill-gap engine)      35%
  - Profile Completeness                      15%
  - Projects                                  20%
  - Assessments (verified skill scores)       20%
  - Certifications                            10%

Assessments: the student's best score in each skill their target role asks
for (required or preferred). The three highest count, so three good
assessments earn the full 20%, and one earns a third of it. With no target
role set, any assessed skill counts.
"""

SKILLS_WEIGHT = 35
PROFILE_WEIGHT = 15
PROJECTS_WEIGHT = 20
ASSESSMENTS_WEIGHT = 20
CERTIFICATIONS_WEIGHT = 10

# Caps: this many (or more) earns full marks in that category.
PROJECTS_CAP = 3
CERTIFICATIONS_CAP = 3
ASSESSMENTS_CAP = 3


def calculate_profile_completeness(profile: dict) -> float:
    checks = []

    checks.append(bool(profile.get("location")))

    education = profile.get("education") or {}
    checks.append(bool(education.get("degree")) and bool(education.get("branch")))

    career_goal = profile.get("career_goal") or {}
    checks.append(bool(career_goal.get("target_role")))

    checks.append(len(profile.get("skills", [])) > 0)

    completed = sum(1 for c in checks if c)
    return round((completed / len(checks)) * 100, 1)


def calculate_assessment_score(assessment_scores=None, relevant_skills=None) -> float:
    """
    assessment_scores: {lowercase skill name: best score percent}
    relevant_skills:   skill names the target role asks for (None/empty = count every assessed skill)
    """
    if not assessment_scores:
        return 0.0

    if relevant_skills:
        wanted = {s.lower().strip() for s in relevant_skills}
        pool = [score for skill, score in assessment_scores.items() if skill in wanted]
    else:
        pool = list(assessment_scores.values())

    top = sorted(pool, reverse=True)[:ASSESSMENTS_CAP]
    return round(sum(top) / ASSESSMENTS_CAP, 1)


def calculate_readiness_score(
    skill_match_percent: float,
    profile: dict,
    certifications_count: int = 0,
    assessment_scores=None,
    relevant_skills=None,
) -> dict:
    projects_count = len(profile.get("projects", []))

    profile_completeness = calculate_profile_completeness(profile)
    projects_score = round(min(projects_count / PROJECTS_CAP, 1.0) * 100, 1)
    certifications_score = round(min(certifications_count / CERTIFICATIONS_CAP, 1.0) * 100, 1)
    assessments_score = calculate_assessment_score(assessment_scores, relevant_skills)

    overall = (
        skill_match_percent * (SKILLS_WEIGHT / 100)
        + profile_completeness * (PROFILE_WEIGHT / 100)
        + projects_score * (PROJECTS_WEIGHT / 100)
        + assessments_score * (ASSESSMENTS_WEIGHT / 100)
        + certifications_score * (CERTIFICATIONS_WEIGHT / 100)
    )

    return {
        "overall_score": round(overall, 1),
        "breakdown": {
            "skills": round(skill_match_percent, 1),
            "profile_completeness": profile_completeness,
            "projects": projects_score,
            "assessments": assessments_score,
            "certifications": certifications_score,
        },
        "weights": {
            "skills": SKILLS_WEIGHT,
            "profile_completeness": PROFILE_WEIGHT,
            "projects": PROJECTS_WEIGHT,
            "assessments": ASSESSMENTS_WEIGHT,
            "certifications": CERTIFICATIONS_WEIGHT,
        },
    }

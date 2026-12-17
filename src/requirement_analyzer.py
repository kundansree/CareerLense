
import re

from src.jd_parser import parse_job_description
from src.skill_extractor import extract_skills


OPTIONAL_PATTERNS = [
    r"\bis a plus\b",
    r"\bare a plus\b",
    r"\bnice to have\b",
    r"\bgood to have\b",
    r"\boptional\b",
    r"\bnot mandatory\b",
    r"\bnot required\b",
    r"\bbonus\b",
    r"\bpreferred but not required\b"
]


def is_optional(text):
    """
    Check whether a requirement is optional.
    """

    return any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in OPTIONAL_PATTERNS
    )


def has_alternatives(text):
    """
    Detect alternative requirements.
    """

    return bool(
        re.search(
            r"\b(?:or|either)\b",
            text,
            re.IGNORECASE
        )
    )


def extract_requirements(job_description):
    """
    Convert job description skills into
    structured requirement groups.
    """

    sections = parse_job_description(
        job_description
    )

    requirements = []

    relevant_sections = [
        "required",
        "preferred",
        "responsibilities"
    ]

    if not any(
        sections[section]
        for section in relevant_sections
    ):
        relevant_sections.append("general")

    for section in relevant_sections:

        for line in sections[section]:

            # Separate sentences and semicolon clauses
            clauses = re.split(
                r"(?<=[.!?])\s+|;\s*",
                line
            )

            for clause in clauses:

                skills = extract_skills(clause)

                if not skills:
                    continue

                priority = section

                if is_optional(clause):
                    priority = "optional"

                # Detect simple OR-based skill lists
                if (
                    has_alternatives(clause)
                    and len(skills) > 1
                    and not re.search(
                        r"\band\b",
                        clause,
                        re.IGNORECASE
                    )
                ):

                    requirements.append({
                        "skills": skills,
                        "type": "alternative",
                        "priority": priority,
                        "source": clause
                    })

                else:

                    for skill in skills:

                        requirements.append({
                            "skills": [skill],
                            "type": "individual",
                            "priority": priority,
                            "source": clause
                        })

    # Remove duplicate requirement groups
    unique_requirements = []
    seen = set()

    for requirement in requirements:

        key = (
            tuple(sorted(requirement["skills"])),
            requirement["type"],
            requirement["priority"]
        )

        if key not in seen:

            seen.add(key)

            unique_requirements.append(
                requirement
            )

    return unique_requirements


def evaluate_requirements(
    resume_skills,
    requirements
):
    """
    Evaluate requirements against resume skills.
    """

    resume_set = set(resume_skills)

    results = []

    for requirement in requirements:

        required_skills = set(
            requirement["skills"]
        )

        matched = sorted(
            required_skills.intersection(
                resume_set
            )
        )

        if requirement["type"] == "alternative":

            satisfied = len(matched) > 0

        else:

            satisfied = required_skills.issubset(
                resume_set
            )

        if satisfied:

            missing = []
            status = "matched"

        elif requirement["priority"] == "optional":

            missing = sorted(required_skills)
            status = "optional_unmatched"

        else:

            missing = sorted(
                required_skills - resume_set
            )

            status = "missing"

        results.append({
            **requirement,
            "matched_skills": matched,
            "missing_skills": missing,
            "satisfied": satisfied,
            "status": status
        })

    return results

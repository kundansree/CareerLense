
import json
import re
import os


# Find the project folder
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

# Path to the skill database
SKILLS_FILE = os.path.join(
    BASE_DIR, "data", "skills.json"
)


# Load the skill database
with open(SKILLS_FILE, "r", encoding="utf-8") as file:
    SKILL_CATEGORIES = json.load(file)


# Alternative names for the same skill
SKILL_ALIASES = {
    "Python": ["Python3", "Python 3"],

    "JavaScript": ["ECMAScript"],
    "TypeScript": ["TS"],

    "HTML": ["HTML5", "HTML 5"],
    "CSS": ["CSS3", "CSS 3"],

    "React": ["React.js", "ReactJS"],
    "Angular": ["AngularJS", "Angular.js"],
    "Vue.js": ["Vue", "VueJS", "Vue JS"],
    "Node.js": ["NodeJS", "Node JS"],
    "Express.js": ["ExpressJS", "Express JS"],
    "Next.js": ["NextJS", "Next JS"],

    "REST API": [
        "REST APIs",
        "RESTful API",
        "RESTful APIs",
        "RESTful Web Services"
    ],

    "Frontend Development": [
        "Front End Development",
        "Front-End Development"
    ],

    "Backend Development": [
        "Back End Development",
        "Back-End Development"
    ],

    "Full Stack Development": [
        "Full-Stack Development"
    ],

    "DBMS": [
        "Database Management System",
        "Database Management Systems",
        "Database Management"
    ],

    "Relational Database Concepts": [
        "Relational Databases",
        "Relational Database",
        "RDBMS"
    ],

    "PostgreSQL": ["Postgres"],

    "Object-Oriented Programming": [
        "OOP",
        "Object Oriented Programming",
        "Object Oriented Design",
        "Object-Oriented Design",
        "OOD"
    ],

    "Data Structures": [
        "DSA",
        "Data Structures and Algorithms",
        "Data Structures & Algorithms"
    ],

    "Algorithms": [
        "DSA",
        "Algorithm Development",
        "Algorithm Design"
    ],

    "Complexity Analysis": [
        "Time Complexity",
        "Space Complexity",
        "Big O Notation",
        "Big-O Notation"
    ],

    "Problem Solving": [
        "Problem-Solving"
    ],

    "Operating Systems": [
        "Operating System"
    ],

    "Natural Language Processing": [
        "NLP"
    ],

    "Machine Learning": ["ML"],
    "Artificial Intelligence": ["AI"],
    "Deep Learning": ["DL"],

    "Large Language Models": [
        "LLM",
        "LLMs",
        "Large Language Model"
    ],

    "Generative AI": [
        "GenAI",
        "Generative Artificial Intelligence"
    ],

    "Scikit-learn": ["sklearn", "Scikit Learn"],

    "Apache Spark": ["Spark"],
    "Apache Hive": ["Hive"],
    "Apache Kafka": ["Kafka"],

    "AWS": ["Amazon Web Services"],
    "Azure": ["Microsoft Azure"],
    "Google Cloud": ["GCP", "Google Cloud Platform"],

    "VS Code": [
        "Visual Studio Code",
        "VSCode"
    ],

    "WSL": ["Windows Subsystem for Linux"],

    "Automated Testing": [
        "Test Automation",
        "Automation Testing",
        "Automated Tests"
    ],

    "Unit Testing": [
        "Unit Tests"
    ],

    "Integration Testing": [
        "Integration Tests"
    ],

    "Test Driven Development": [
        "TDD",
        "Test-Driven Development"
    ],

    "Software Development Life Cycle": [
        "SDLC",
        "Software Development Lifecycle"
    ],

    "Distributed Systems": [
        "Distributed Computing",
        "Distributed System"
    ],

    "Production Monitoring": [
        "Real-Time Monitoring",
        "Service Monitoring",
        "Application Monitoring"
    ],

    "Identity and Access Management": [
        "IAM"
    ],

    "Cybersecurity": [
        "Cyber Security"
    ],

    "Self Motivation": [
        "Self-Motivated",
        "Self Motivation",
        "Self Starter"
    ],

    "Quick Learning": [
        "Quick Learner",
        "Quickly Learn New Technologies",
        "Fast Learner"
    ],

    "Analytical Thinking": [
        "Analytical Skills"
    ]
}


def normalize_text(text):
    """
    Normalize capitalization, hyphens,
    underscores and whitespace.
    """

    text = text.lower()

    # Normalize different types of hyphens
    text = re.sub(r"[-_\u2010-\u2015]", " ", text)

    # Normalize multiple spaces and line breaks
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def create_pattern(skill):
    """
    Create a regex pattern with safe boundaries.
    Prevent C from matching C++ or C#.
    Prevent Java from matching JavaScript.
    """

    skill = normalize_text(skill)

    escaped_skill = re.escape(skill)

    escaped_skill = escaped_skill.replace(
        r"\ ", r"\s+"
    )

    pattern = (
        r"(?<![a-z0-9_+#])"
        + escaped_skill
        + r"(?![a-z0-9_+#])"
    )

    return pattern


def skill_exists(text, skill):
    """
    Check whether a skill exists in the text.
    Handle ambiguous short programming names.
    """

    if skill == "C":

        # Require an uppercase standalone C
        # Do not match C++ or C#
        pattern = r"(?<![\w+#])C(?![\w+#])"

        return bool(re.search(pattern, text))

    if skill == "R":

        # Require uppercase standalone R
        pattern = r"(?<![\w+#])R(?![\w+#])"

        return bool(re.search(pattern, text))

    if skill == "Go":

        # Avoid matching ordinary phrases
        # such as "go to" or "go ahead"
        pattern = (
            r"\bGolang\b|"
            r"\bGo programming\b|"
            r"\bGo language\b|"
            r"\bGo developer\b|"
            r"\bGo(?=\s*[,;/|])|"
            r"(?<=[,;/|])\s*Go\b"
        )

        return bool(re.search(pattern, text))

    normalized_text = normalize_text(text)

    pattern = create_pattern(skill)

    return bool(
        re.search(pattern, normalized_text)
    )


def extract_skills(text):
    """
    Extract canonical skills using the skill
    database and alternative skill names.
    """

    if not text or not isinstance(text, str):
        return []

    found_skills = set()

    for category, skills in SKILL_CATEGORIES.items():

        for skill in skills:

            # Check the original skill name
            if skill_exists(text, skill):

                found_skills.add(skill)

                continue

            # Check alternative names
            aliases = SKILL_ALIASES.get(skill, [])

            for alias in aliases:

                if skill_exists(text, alias):

                    found_skills.add(skill)

                    break

    # Return unique skills in alphabetical order
    return sorted(found_skills)


def categorize_skills(skills):
    """
    Organize detected skills into categories.
    """

    categorized = {}

    skill_set = set(skills)

    for category, category_skills in SKILL_CATEGORIES.items():

        matched = sorted(
            skill_set.intersection(category_skills)
        )

        if matched:
            categorized[category] = matched

    return categorized

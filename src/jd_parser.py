
import re


# Common headings found in job descriptions
SECTION_HEADINGS = {
    "required": [
        "required skills",
        "required qualifications",
        "minimum qualifications",
        "basic qualifications",
        "mandatory skills",
        "essential skills",
        "must have",
        "must have skills",
        "requirements",
        "what you need",
        "what you'll need",
        "technical requirements",
        "technical skills"
    ],

    "preferred": [
        "desired skills",
        "desired qualifications",
        "preferred skills",
        "preferred qualifications",
        "nice to have",
        "good to have",
        "bonus skills",
        "additional skills",
        "optional skills",
        "preferred experience"
    ],

    "responsibilities": [
        "responsibilities",
        "responsibility",
        "key responsibilities",
        "job responsibilities",
        "roles and responsibilities",
        "what you'll do",
        "what you will do",
        "your responsibilities",
        "duties",
        "about the role",
        "role overview",
        "job description"
    ],

    "eligibility": [
        "eligibility",
        "eligibility criteria",
        "education",
        "educational qualifications",
        "academic requirements"
    ],

    "excluded": [
        "about us",
        "about the company",
        "company overview",
        "company description",
        "about salesforce",
        "about futureforce",
        "about futureforce university recruiting",
        "benefits",
        "perks",
        "what we offer",
        "compensation",
        "salary",
        "accommodations",
        "posting statement",
        "equal opportunity employer",
        "equal employment opportunity",
        "privacy statement",
        "disclaimer",
        "unleash your potential",
        "how to apply"
    ]
}


def clean_line(line):
    """
    Remove common formatting characters
    from copied job descriptions.
    """

    line = line.replace("\u00a0", " ")

    line = re.sub(
        r"^[\s*#>\-•●▪◦]+",
        "",
        line
    )

    line = re.sub(
        r"[*\\]+$",
        "",
        line
    )

    return line.strip()


def identify_section(line):
    """
    Identify the section represented
    by a job description heading.
    """

    normalized = clean_line(line).lower()

    normalized = re.sub(
        r"\s+",
        " ",
        normalized
    ).strip()

    for section, headings in SECTION_HEADINGS.items():

        for heading in sorted(
            headings,
            key=len,
            reverse=True
        ):

            if normalized.rstrip(":") == heading:
                return section

            if normalized.startswith(heading + ":"):
                return section

            if normalized.startswith(
                heading + " includes"
            ):
                return section

    # Detect company-specific About headings
    if normalized.startswith("about "):

        if len(normalized.split()) <= 8:
            return "excluded"

    return None


def get_inline_content(line):
    """
    Extract content written on the
    same line as a section heading.
    """

    if ":" in line:

        content = line.split(":", 1)[1]

        return clean_line(content)

    return ""


def parse_job_description(job_description):
    """
    Divide a job description into
    meaningful sections.
    """

    sections = {
        "required": [],
        "preferred": [],
        "responsibilities": [],
        "eligibility": [],
        "excluded": [],
        "general": []
    }

    if not isinstance(job_description, str):
        return sections

    current_section = "general"

    lines = job_description.splitlines()

    for raw_line in lines:

        line = clean_line(raw_line)

        if not line:
            continue

        section = identify_section(line)

        if section is not None:

            current_section = section

            inline_content = get_inline_content(line)

            if inline_content:
                sections[current_section].append(
                    inline_content
                )

            continue

        sections[current_section].append(line)

    return sections


def get_relevant_job_text(job_description):
    """
    Return job-related content while
    excluding company descriptions,
    benefits and legal information.
    """

    sections = parse_job_description(
        job_description
    )

    relevant_lines = []

    relevant_sections = [
        "required",
        "preferred",
        "responsibilities"
    ]

    for section in relevant_sections:

        relevant_lines.extend(
            sections[section]
        )

    # Fallback for unstructured job descriptions
    if not relevant_lines:

        relevant_lines.extend(
            sections["general"]
        )

    return "\n".join(relevant_lines)


def get_section_text(job_description, section):
    """
    Return the text belonging to
    a specific job description section.
    """

    sections = parse_job_description(
        job_description
    )

    return "\n".join(
        sections.get(section, [])
    )

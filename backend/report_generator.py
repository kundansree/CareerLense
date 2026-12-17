from io import BytesIO
from xml.sax.saxutils import escape
from datetime import date

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether
)

# Warm Luxury branding

CREAM = colors.HexColor("#F8F1E5")
BROWN = colors.HexColor("#45352D")
GOLD = colors.HexColor("#C38B58")
SURFACE = colors.HexColor("#FFFAF1")
MUTED = colors.HexColor("#78685B")
ACCENT = colors.HexColor("#86502C")


def generate_growth_report(data):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=42,
        leftMargin=42,
        topMargin=65,
        bottomMargin=55,
        title="CareerLens - Growth Roadmap",
        author="CareerLens"
    )

    story = []

    styles = {
        "title": ParagraphStyle(
            "Title",
            fontName="Helvetica-Bold",
            fontSize=32,
            leading=36,
            textColor=BROWN,
            spaceAfter=12
        ),

        "heading": ParagraphStyle(
            "Heading",
            fontName="Helvetica-Bold",
            fontSize=17,
            leading=21,
            textColor=BROWN,
            spaceBefore=18,
            spaceAfter=8,
            keepWithNext=True
        ),

        "body": ParagraphStyle(
            "Body",
            fontName="Helvetica",
            fontSize=10,
            leading=15,
            textColor=BROWN,
            spaceAfter=6
        ),

        "small": ParagraphStyle(
            "Small",
            fontName="Helvetica",
            fontSize=8.5,
            leading=12,
            textColor=MUTED,
            spaceAfter=6
        ),

        "label": ParagraphStyle(
            "Label",
            fontName="Helvetica-Bold",
            fontSize=9,
            leading=13,
            textColor=ACCENT,
            spaceAfter=5
        ),

        "metric": ParagraphStyle(
            "Metric",
            fontName="Helvetica-Bold",
            fontSize=26,
            leading=32,
            textColor=BROWN,
            alignment=1
        ),

        "metric_label": ParagraphStyle(
            "MetricLabel",
            fontName="Helvetica",
            fontSize=9,
            leading=13,
            textColor=MUTED,
            alignment=1
        )
    }

    def paragraph(text, style="body"):
        return Paragraph(
            escape(str(text)),
            styles[style]
        )

    def add(text, style="body"):
        story.append(paragraph(text, style))

    def format_score(value):
        if value is None:
            return "N/A"
        return f"{float(value):.1f}%"

    def compact_list(items, limit=8):
        items = list(dict.fromkeys(items))

        visible = items[:limit]
        remaining = len(items) - len(visible)

        text = ", ".join(visible)

        if remaining > 0:
            text += f" (+{remaining} more on website)"

        return text

    def shorten(text, limit=180):
        text = str(text)

        if len(text) <= limit:
            return text

        return text[:limit].rsplit(" ", 1)[0] + "..."

    # Read analysis data

    summary = data.get("score_summary", {})
    categories = summary.get("category_scores", {})

    weighted_score = summary.get("weighted_score")

    required_coverage = categories.get(
        "required", {}
    ).get("percentage")

    strengths = data.get("strengths", [])
    requirements = data.get("requirements", [])
    recommendations = data.get("recommendations", {})

    # PAGE 1 - CAREER SNAPSHOT

    add("01 / YOUR CAREER SNAPSHOT", "label")
    add("Your next chapter.", "title")
    add("Progress over perfection.", "body")

    add(
        date.today().strftime("%d %B %Y"),
        "small"
    )

    story.append(Spacer(1, 10))

    metrics = [
        [
            paragraph(
                format_score(weighted_score),
                "metric"
            ),
            paragraph(
                format_score(required_coverage),
                "metric"
            ),
            paragraph(
                len(strengths),
                "metric"
            )
        ],
        [
            paragraph("Role alignment", "metric_label"),
            paragraph("Required coverage", "metric_label"),
            paragraph("Matching skills", "metric_label")
        ]
    ]

    metric_table = Table(
        metrics,
        colWidths=[(document.width - 12) / 3] * 3
    )

    metric_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CREAM),
        ("BOX", (0, 0), (-1, -1), 0.6, GOLD),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, 0), 15),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 15)
    ]))

    story.append(metric_table)

    # Strengths

    add("Your superpowers.", "heading")

    if strengths:
        add(
            compact_list(strengths, 18)
        )
    else:
        add("No direct skill matches detected yet.")

    # Growth opportunities

    add("Your next unlocks.", "heading")

    priority_groups = [
        ("required", "ESSENTIAL"),
        ("preferred", "PREFERRED"),
        ("responsibilities", "PRACTICAL EXPERIENCE"),
        ("general", "ADDITIONAL")
    ]

    seen = set()
    has_growth = False

    for priority, label in priority_groups:

        items = []

        for requirement in requirements:

            if requirement.get("priority") != priority:
                continue

            if requirement.get("satisfied", False):
                continue

            skills = requirement.get("skills", [])

            if not skills:
                continue

            separator = (
                " or "
                if requirement.get("type") == "alternative"
                else ", "
            )

            name = separator.join(skills)

            key = (
                tuple(sorted(skills)),
                requirement.get("type")
            )

            if key not in seen:
                items.append(name)
                seen.add(key)

        if items:
            has_growth = True
            add(label, "label")
            add(shorten(compact_list(items, 6), 250))

    if not has_growth:
        if requirements:
            add("No unmet non-optional requirements detected.")
        else:
            add("No recognizable skill requirements detected.")

    story.append(Spacer(1, 12))

    add(
        "Alignment reflects detected resume content, "
        "not verified proficiency, an ATS score or "
        "hiring probability.",
        "small"
    )

    # PAGE 2 - ACTION PLAN

    story.append(PageBreak())

    add("02 / YOUR PERSONAL ACTION PLAN", "label")
    add("Your level-up plan.", "title")
    add("Start small. Build something real.")

    action_groups = [
        ("high_priority", "Essential"),
        ("medium_priority", "Preferred"),
        ("additional_skills", "Practical experience"),
        ("optional_skills", "Optional")
    ]

    actions = []

    for key, label in action_groups:

        for item in recommendations.get(key, []):

            actions.append((label, item))

    def clean_recommendation(item):

        name, separator, guidance = item.partition(": ")

        if not separator:
            return "Next step", shorten(item, 220)

        guidance = guidance.replace(
            "If you already know this skill, "
            "demonstrate it through relevant resume examples. "
            "Otherwise, consider this learning pathway: ",
            ""
        )

        guidance = guidance.replace(
            " This is an optional opportunity "
            "to broaden your profile.",
            ""
        )

        if " pathway: " in guidance:

            return (
                name,
                "Choose one alternative. Explore its "
                "fundamentals and build a small project."
            )

        guidance = guidance.replace(
            "Mini-project:", "Build:"
        )

        return shorten(name, 80), shorten(guidance, 250)

    for index, (priority, item) in enumerate(
        actions[:3], start=1
    ):

        name, guidance = clean_recommendation(item)

        card = Table(
            [
                [
                    paragraph(
                        f"STEP {index:02d} / {priority.upper()}",
                        "label"
                    )
                ],
                [
                    paragraph(name, "heading")
                ],
                [
                    paragraph(guidance)
                ]
            ],
            colWidths=[document.width - 12]
        )

        card.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), SURFACE),
            ("BOX", (0, 0), (-1, -1), 0.6, GOLD),
            ("LEFTPADDING", (0, 0), (-1, -1), 14),
            ("RIGHTPADDING", (0, 0), (-1, -1), 14),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
        ]))

        story.append(
            KeepTogether([
                card,
                Spacer(1, 10)
            ])
        )

    if not actions:
        add(
            "Keep building practical projects and "
            "documenting your existing knowledge."
        )

    # Optional opportunities

    optional = []

    for requirement in requirements:

        if (
            requirement.get("priority") == "optional"
            and not requirement.get("satisfied", False)
        ):

            separator = (
                " or "
                if requirement.get("type") == "alternative"
                else ", "
            )

            name = separator.join(
                requirement.get("skills", [])
            )

            if name:
                optional.append(name)

    if optional:

        add("Bonus opportunities.", "heading")
        add(shorten(compact_list(optional, 6), 180))

    if len(actions) > 3:
        add(
            f"Explore {len(actions) - 3} additional learning "
            "pathways in your online CareerLens analysis.",
            "small"
        )

    add(
        "If you already know a suggested skill, "
        "focus on demonstrating it rather than relearning it.",
        "small"
    )

    # Closing message

    story.append(Spacer(1, 10))

    add("You're a person. Not a percentage.", "heading")

    # Header and footer

    def decorate_page(canvas, doc):

        width, height = A4

        canvas.saveState()

        canvas.setFillColor(BROWN)

        canvas.rect(
            0,
            height - 43,
            width,
            43,
            fill=1,
            stroke=0
        )

        canvas.setFillColor(CREAM)
        canvas.setFont("Helvetica-Bold", 17)

        canvas.drawString(
            42,
            height - 28,
            "careerlens"
        )

        canvas.setFillColor(GOLD)

        canvas.circle(
            132,
            height - 22,
            4,
            fill=1,
            stroke=0
        )

        canvas.setFillColor(CREAM)
        canvas.setFont("Helvetica", 8)

        canvas.drawRightString(
            width - 42,
            height - 26,
            "YOUR GROWTH ROADMAP"
        )

        canvas.setStrokeColor(GOLD)
        canvas.line(42, 40, width - 42, 40)

        canvas.setFillColor(MUTED)
        canvas.setFont("Helvetica", 8)

        canvas.drawString(
            42,
            25,
            "CareerLens | Built for growth, not judgment."
        )

        canvas.drawRightString(
            width - 42,
            25,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        story,
        onFirstPage=decorate_page,
        onLaterPages=decorate_page
    )

    buffer.seek(0)

    return buffer
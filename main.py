from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from datetime import datetime
from reportlab.lib.utils import simpleSplit

PAGE_WIDTH, PAGE_HEIGHT = A4

LEFT_MARGIN = 72
RIGHT_MARGIN = PAGE_WIDTH - 72
TOP_MARGIN = PAGE_HEIGHT - 72
BOTTOM_MARGIN = 72
LINE_HEIGHT = 14

NAME_X = 300
TEXT_X = 72
SECTION_X = 72
BULLET_X = 108


# ----------------- HELPERS -----------------

def draw_text(c, text, x, y, max_width, size=10, bold=False):
    font = "Helvetica-Bold" if bold else "Helvetica"
    c.setFont(font, size)

    lines = simpleSplit(text, font, size, max_width)
    for line in lines:
        if y < BOTTOM_MARGIN:
            c.showPage()
            y = TOP_MARGIN
            c.setFont(font, size)

        c.drawString(x, y, line)
        y -= LINE_HEIGHT

    return y


def draw_bullet(c, text, y):
    y = draw_text(c, "•", BULLET_X - 12, y, 12)
    return draw_text(
        c,
        text,
        BULLET_X,
        y + LINE_HEIGHT,          # align bullet text with dot
        RIGHT_MARGIN - BULLET_X
    )


def generate_output_path(name, output_dir):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = name.replace(" ", "_")
    return f"{output_dir}/{safe_name}_{timestamp}.pdf"


# ----------------- RENDERER -----------------

def render_resume_from_state(state):
    OUTPUT_DIR = "OutputFolder"
    resume = state["resume"]
    output_path = generate_output_path(resume["name"], OUTPUT_DIR)

    c = canvas.Canvas(output_path, pagesize=A4)
    y = TOP_MARGIN

    # Name
    y = draw_text(
        c,
        resume["name"],
        NAME_X,
        y,
        RIGHT_MARGIN - NAME_X,
        size=14,
        bold=True
    )
    y -= 20

    # Summary
    for line in resume.get("summary", []):
        y = draw_text(c, line, TEXT_X, y, RIGHT_MARGIN - TEXT_X)
        y -= 4

    y -= 16

    # Career Summary
    career = resume["sections"].get("Career Summary", [])
    if career:
        y = draw_text(c, "Career Summary", SECTION_X, y, RIGHT_MARGIN - SECTION_X, size=12, bold=True)
        y -= 8

        for point in career:
            y = draw_bullet(c, point, y)
            y -= 4

        y -= 16

    # Skillset
    skills = resume["sections"].get("Skillset", {})
    if skills:
        y = draw_text(c, "Skillset", SECTION_X, y, RIGHT_MARGIN - SECTION_X, size=12, bold=True)
        y -= 8

        for label, items in skills.items():
            y = draw_text(c, f"{label}:", TEXT_X, y, RIGHT_MARGIN - TEXT_X, bold=True)
            y = draw_text(c, ", ".join(items), TEXT_X, y, RIGHT_MARGIN - TEXT_X)
            y -= 6

        y -= 10

    # Projects
    projects = resume["sections"].get("Project Showcase", [])
    if projects:
        y = draw_text(c, "Project Showcase", SECTION_X, y, RIGHT_MARGIN - SECTION_X, size=12, bold=True)
        y -= 8

        for project in projects:
            y = draw_text(
                c,
                f"Project Name: {project['title']}",
                TEXT_X,
                y,
                RIGHT_MARGIN - TEXT_X,
                bold=True
            )

            y = draw_text(
                c,
                f"Technologies/Libraries: {', '.join(project['technologies'])}",
                TEXT_X,
                y,
                RIGHT_MARGIN - TEXT_X
            )
            y -= 4

            for p in project["points"]:
                y = draw_bullet(c, p, y)
                y -= 2

            y -= 10

    # Education
    education = resume["sections"].get("Education", [])
    if education:
        y = draw_text(c, "Education", SECTION_X, y, RIGHT_MARGIN - SECTION_X, size=12, bold=True)
        y -= 8

        for edu in education:
            y = draw_bullet(c, edu, y)
            y -= 4

    c.save()
    print("PDF generated:", output_path)

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

PAGE_WIDTH, PAGE_HEIGHT = A4

LEFT_MARGIN = 72
RIGHT_MARGIN = PAGE_WIDTH - 72
TOP_MARGIN = PAGE_HEIGHT - 72
LINE_HEIGHT = 14

NAME_X = 420
TEXT_X = 72
SECTION_X = 72
BULLET_X = 108


def draw_text(c, text, x, y, size=10, bold=False):
    font = "Helvetica-Bold" if bold else "Helvetica"
    c.setFont(font, size)
    c.drawString(x, y, text)


def draw_bullet(c, text, y):
    draw_text(c, "•", BULLET_X - 12, y)
    draw_text(c, text, BULLET_X, y)


def check_page_break(c, y):
    if y < 72:
        c.showPage()
        return TOP_MARGIN
    return y


def render_resume_from_state(state, output_path="output/final_resume.pdf"):
    resume = state["resume"]

    c = canvas.Canvas(output_path, pagesize=A4)
    y = TOP_MARGIN

    draw_text(c, resume["name"], NAME_X, y, size=14, bold=True)
    y -= 30

    for line in resume.get("summary", []):
        y = check_page_break(c, y)
        draw_text(c, line, TEXT_X, y)
        y -= LINE_HEIGHT

    y -= 20

    career = resume["sections"].get("Career Summary", [])
    if career:
        draw_text(c, "Career Summary", SECTION_X, y, size=12, bold=True)
        y -= 18

        for point in career:
            y = check_page_break(c, y)
            draw_bullet(c, point, y)
            y -= LINE_HEIGHT

        y -= 20

    skills = resume["sections"].get("Skillset", {})
    if skills:
        draw_text(c, "Skillset", SECTION_X, y, size=12, bold=True)
        y -= 18

        for label, items in skills.items():
            y = check_page_break(c, y)
            draw_text(c, f"{label}:", TEXT_X, y, bold=True)
            y -= LINE_HEIGHT
            draw_text(c, ", ".join(items), TEXT_X, y)
            y -= 18

        y -= 10

    projects = resume["sections"].get("Project Showcase", [])
    if projects:
        draw_text(c, "Project Showcase", SECTION_X, y, size=12, bold=True)
        y -= 18

        for project in projects:
            y = check_page_break(c, y)

            draw_text(
                c,
                f"Project Name: {project['title']}",
                TEXT_X,
                y,
                bold=True
            )
            y -= LINE_HEIGHT

            draw_text(
                c,
                f"Technologies/Libraries: {', '.join(project['technologies'])}",
                TEXT_X,
                y
            )
            y -= 16

            for p in project["points"]:
                y = check_page_break(c, y)
                draw_bullet(c, p, y)
                y -= LINE_HEIGHT

            y -= 16

  
    education = resume["sections"].get("Education", [])
    if education:
        draw_text(c, "Education", SECTION_X, y, size=12, bold=True)
        y -= 18

        for edu in education:
            y = check_page_break(c, y)
            draw_bullet(c, edu, y)
            y -= LINE_HEIGHT

    c.save()
    print("PDF generated:", output_path)

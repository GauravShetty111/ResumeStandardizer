from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import simpleSplit, ImageReader
from datetime import datetime
import os

# ---------------- PAGE CONFIG ----------------

PAGE_WIDTH, PAGE_HEIGHT = A4
LEFT_MARGIN = 72
RIGHT_MARGIN = PAGE_WIDTH - 72
TOP_MARGIN = PAGE_HEIGHT - 72
BOTTOM_MARGIN = 72
LINE_HEIGHT = 14
HEADER_HEIGHT = 90

# ---------------- COLORS ----------------

BG_DARK = HexColor("#0A0F20")
PRIMARY = HexColor("#2155D5")
SECTION = HexColor("#0B3A3E")
TEXT = HexColor("#091448")

# ---------------- HELPERS ----------------

def draw_text(c, text, x, y, max_width, size=10, bold=False, color=TEXT):
    font = "Helvetica-Bold" if bold else "Helvetica"
    c.setFont(font, size)
    c.setFillColor(color)

    lines = simpleSplit(text, font, size, max_width)
    for line in lines:
        if y < BOTTOM_MARGIN:
            c.showPage()
            draw_header(c)
            y = TOP_MARGIN - HEADER_HEIGHT
        c.drawString(x, y, line)
        y -= LINE_HEIGHT

    return y


def draw_bullet(c, text, y):
    c.setFont("Helvetica-Bold", 10)
    c.setFillColor(PRIMARY)
    c.drawString(LEFT_MARGIN, y, "•")
    return draw_text(
        c,
        text,
        LEFT_MARGIN + 14,
        y,
        RIGHT_MARGIN - LEFT_MARGIN - 14
    )


def section_title(c, title, y):
    y = draw_text(
        c,
        title.upper(),
        LEFT_MARGIN,
        y,
        RIGHT_MARGIN - LEFT_MARGIN,
        size=12,
        bold=True,
        color=SECTION
    )
    c.setStrokeColor(SECTION)
    c.setLineWidth(1)
    c.line(LEFT_MARGIN, y + 6, RIGHT_MARGIN, y + 6)
    return y - 14


def output_path(name):
    os.makedirs("OutputFolder", exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"OutputFolder/{name.replace(' ', '_')}_{ts}.pdf"

# ---------------- HEADER ----------------

def draw_header(c, logo_path="refernce/logoWhite.png"):
    # Header background
    c.setFillColor(BG_DARK)
    c.rect(0, PAGE_HEIGHT - HEADER_HEIGHT, PAGE_WIDTH, HEADER_HEIGHT, stroke=0, fill=1)

    # Company Name (LEFT aligned)
    c.setFillColor(PRIMARY)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(
        LEFT_MARGIN,
        PAGE_HEIGHT - HEADER_HEIGHT + 45,
        ""
    )

    # Tagline (LEFT aligned)
    c.setFont("Helvetica", 9)
    c.setFillColor(white)
    c.drawString(
        LEFT_MARGIN,
        PAGE_HEIGHT - HEADER_HEIGHT + 28,
        ""
    )

    # Logo (RIGHT aligned)
    if os.path.exists(logo_path):
        logo_width = 80
        logo_height = 64
        x_logo = PAGE_WIDTH - RIGHT_MARGIN -40
        y_logo = PAGE_HEIGHT - HEADER_HEIGHT + 10

        logo = ImageReader(logo_path)
        c.drawImage(
            logo,
            x_logo,
            y_logo,
            width=logo_width,
            height=logo_height,
            mask="auto"
        )



# ---------------- RENDERER ----------------

def render_resume_from_state(state):
    resume = state["resume"]
    c = canvas.Canvas(output_path(resume["name"]), pagesize=A4)
    draw_header(c)

    y = PAGE_HEIGHT - HEADER_HEIGHT - 30

    y = draw_text(
        c,
        resume["name"],
        LEFT_MARGIN,
        y,
        RIGHT_MARGIN - LEFT_MARGIN,
        size=20,
        bold=True,
        color=PRIMARY
    )
    y -= 16

    # Summary
    for line in resume.get("summary", []):
        y = draw_text(c, line, LEFT_MARGIN, y, RIGHT_MARGIN - LEFT_MARGIN)
        y -= 4

    y -= 16

    # Career Summary
    career = resume["sections"].get("Career Summary", [])
    if career:
        y = section_title(c, "Career Summary", y)
        for point in career:
            y = draw_bullet(c, point, y)
            y -= 4

    y -= 10
    skills = resume["sections"].get("Skillset", {})
    if skills:
        y = section_title(c, "Skillset", y)

        for label, items in skills.items():
            # Label
            y = draw_text(
                c,
                f"{label}:",
                LEFT_MARGIN,
                y,
                RIGHT_MARGIN - LEFT_MARGIN,
                bold=True,
                color=PRIMARY
            )

            # Values (indented, wrapped safely)
            y = draw_text(
                c,
                ", ".join(items),
                LEFT_MARGIN + 20,
                y,
                RIGHT_MARGIN - LEFT_MARGIN - 20
            )

            y -= 6

    y -= 10

    # Projects
    projects = resume["sections"].get("Project Showcase", [])
    if projects:
        y = section_title(c, "Project Showcase", y)
        for project in projects:
            y = draw_text(
                c,
                project["title"],
                LEFT_MARGIN,
                y,
                RIGHT_MARGIN - LEFT_MARGIN,
                bold=True,
                color=PRIMARY
            )
            y = draw_text(
                c,
                "Technologies: " + ", ".join(project["technologies"]),
                LEFT_MARGIN,
                y,
                RIGHT_MARGIN - LEFT_MARGIN,
                color=TEXT
            )
            for p in project["points"]:
                y = draw_bullet(c, p, y)
            y -= 8

    # Education
    education = resume["sections"].get("Education", [])
    if education:
        y = section_title(c, "Education", y)
        for edu in education:
            y = draw_bullet(c, edu, y)

    c.save()
    print("PDF generated successfully")


# ---------------- SAMPLE STATE ----------------

state = {
    "resume": {
        "name": "Shetty Gaurav Jagadeesha",
        "summary": [
            "Backend-focused full stack developer with strong fundamentals in system design and distributed architectures.",
            "Hands-on experience building scalable, production-grade systems and agentic AI workflows.",
            "Comfortable working across backend, infrastructure, and AI-driven automation pipelines."
        ],
        "sections": {
            "Career Summary": [
                "7+ years of experience in backend and distributed systems development",
                "Designed and scaled services handling millions of users and high-throughput workloads",
                "Migrated monolithic architectures to microservices for improved scalability and maintainability",
                "Built fault-tolerant APIs with proper logging, monitoring, and alerting",
                "Worked extensively with agent-based architectures, LangGraph, and LLM-driven systems",
                "Collaborated closely with frontend, DevOps, and product teams to deliver end-to-end features"
            ],
            "Skillset": {
                "Languages": [
                    "Python", "JavaScript", "Go", "TypeScript", "SQL"
                ],
                "Backend": [
                    "Node.js", "FastAPI", "Express", "REST APIs", "GraphQL"
                ],
                "Databases": [
                    "PostgreSQL", "MongoDB", "Redis", "Database Indexing", "Query Optimization"
                ],
                "Infrastructure & Tools": [
                    "Docker", "Git", "CI/CD Pipelines", "Linux", "Cloud Deployments"
                ]
            },
            "Project Showcase": [
                {
                    "title": "AI Resume Standardizer",
                    "technologies": ["LangGraph", "Python", "LLMs", "ReportLab"],
                    "points": [
                        "Designed an agentic pipeline to ingest, parse, validate, and normalize resumes from multiple formats",
                        "Implemented deterministic PDF rendering using ReportLab with consistent layouts",
                        "Supported schema validation and automated content cleanup using LLM-assisted parsing",
                        "Enabled batch processing of resumes with local folder ingestion and output"
                    ]
                },
                {
                    "title": "AI-Powered Interview Bot",
                    "technologies": ["Node.js", "React", "LLMs", "WebSockets"],
                    "points": [
                        "Built an AI bot capable of conducting technical interviews through structured conversations",
                        "Generated dynamic interview questions based on candidate responses",
                        "Integrated real-time code editor and evaluation workflows",
                        "Focused on backend scalability and conversation orchestration"
                    ]
                }
            ],
            "Education": [
                "Bachelor of Engineering in Software Engineering – VTU Belagavi",
                "Relevant Coursework: Data Structures, Operating Systems, Databases, Software Engineering"
            ]
        }
    }
}

# ---------------- RUN ----------------


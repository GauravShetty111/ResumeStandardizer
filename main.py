from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import simpleSplit, ImageReader
from reportlab.platypus import Table, TableStyle
from datetime import datetime
import os

# ---------------- PAGE CONFIG ----------------

PAGE_WIDTH, PAGE_HEIGHT = A4
LEFT_MARGIN = 72
RIGHT_MARGIN = PAGE_WIDTH - 72
BOTTOM_MARGIN = 72
LINE_HEIGHT = 14
SECTION_SPACING = 30
BASE_HEADER_HEIGHT = 70
CONTACT_EXTRA_HEIGHT = 60  # more fields
SPACE_BEFORE_SECTION=20
FIRST_PAGE_HEADER_HEIGHT = 110
OTHER_PAGE_HEADER_HEIGHT = 60
CURRENT_PAGE = 1

LOGO_X_FIRST_PAGE = LEFT_MARGIN  -30      # current position
LOGO_X_OTHER_PAGES = 20                # more left (near page edge)


# ---------------- COLORS ----------------

BG_DARK = HexColor("#0A0F20")
SECTION = HexColor("#0B3A3E")
TEXT = HexColor("#091448")
TABLE_BG = HexColor("#F7F9FC")

# ---------------- OUTPUT ----------------

def output_path(name):
    os.makedirs("OutputFolder", exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"OutputFolder/{name.replace(' ', '_')}_{ts}.pdf"

# ---------------- HEADER ----------------

def draw_header(c, name, contact, page_no, logo_path="refernce/logoWhite.png"):
    is_first_page = page_no == 1
    header_height = FIRST_PAGE_HEADER_HEIGHT if is_first_page else OTHER_PAGE_HEADER_HEIGHT

    # Background
    c.setFillColor(BG_DARK)
    c.rect(0, PAGE_HEIGHT - header_height, PAGE_WIDTH, header_height, 0, 1)

    # Logo (LEFT – ALL pages)
    # Logo position based on page
    logo_x = LOGO_X_FIRST_PAGE if is_first_page else LOGO_X_OTHER_PAGES

    if os.path.exists(logo_path):
        logo = ImageReader(logo_path)
        c.drawImage(
            logo,
            logo_x,
            PAGE_HEIGHT - header_height + 10,
            width=80,
            height=header_height - 20,
            preserveAspectRatio=True,
            mask="auto",
        )


    # Name + Contact (RIGHT – ONLY first page)
    if is_first_page:
        right_x = RIGHT_MARGIN
        y = PAGE_HEIGHT - 30

        c.setFont("Helvetica-Bold", 20)
        c.setFillColor(white)
        name_width = c.stringWidth(name, "Helvetica-Bold", 20)
        c.drawString(right_x - name_width, y, name)
        y -= 22

        # -------- CONTACT (ONLY IF PRESENT) --------
        if contact:
            c.setFont("Helvetica", 9)
            for label, value, link in [
                ("Phone", contact.get("phone"), f"tel:{contact.get('phone')}"),
                ("Email", contact.get("email"), f"mailto:{contact.get('email')}"),
                ("LinkedIn", contact.get("linkedin"), contact.get("linkedin")),
                ("GitHub", contact.get("github"), contact.get("github")),
                ("Location", contact.get("location"), None),
            ]:
                if value:
                    text = f"{label}: {value}"
                    width = c.stringWidth(text, "Helvetica", 9)
                    x = right_x - width
                    c.drawString(x, y, text)
                    if link:
                        c.linkURL(link, (x, y, x + width, y + 10))
                    y -= 12


    # 🔴 RESET CANVAS STATE
    c.setFillColor(TEXT)
    c.setFont("Helvetica", 10)

    return header_height

def start_new_page(c, name, contact):
    global CURRENT_PAGE
    CURRENT_PAGE += 1
    c.showPage()

    header_height = draw_header(c, name, contact, CURRENT_PAGE)
    return PAGE_HEIGHT - header_height - 30




def draw_text(c, text, x, y, max_width, name, contact, size=10, bold=False):
    font = "Helvetica-Bold" if bold else "Helvetica"
    c.setFont(font, size)
    c.setFillColor(TEXT)

    for line in simpleSplit(text, font, size, max_width):
        if y < BOTTOM_MARGIN:
            y = start_new_page(c, name, contact)
            c.setFont(font, size)
            c.setFillColor(TEXT)
        c.drawString(x, y, line)
        y -= LINE_HEIGHT
    return y

def draw_bullet(c, text, y, name, contact):
    lines = simpleSplit(text, "Helvetica", 10, RIGHT_MARGIN - LEFT_MARGIN - 14)
    required = len(lines) * LINE_HEIGHT

    if y - required < BOTTOM_MARGIN:
        y = start_new_page(c, name, contact)

    c.setFont("Helvetica-Bold", 10)
    c.drawString(LEFT_MARGIN, y, "•")

    c.setFont("Helvetica", 10)
    for line in lines:
        c.drawString(LEFT_MARGIN + 14, y, line)
        y -= LINE_HEIGHT
    return y

def section_title(c, title, y, name, contact):
    y -= SPACE_BEFORE_SECTION
    if y < BOTTOM_MARGIN + 30:
        y = start_new_page(c, name, contact)

    c.setFont("Helvetica-Bold", 12)
    c.setFillColor(SECTION)
    c.drawString(LEFT_MARGIN, y, title.upper())
    y -= 6
    c.line(LEFT_MARGIN, y, RIGHT_MARGIN, y)
    return y - 16

# ---------------- SKILLSET ----------------

def draw_skillset_table(c, skillset, y, name, contact):
    table_data = [["Domain", "Category", "Skills"]]

    for domain, domain_data in skillset.items():

        # -------- CASE 1: DOMAIN IS A LIST --------
        if isinstance(domain_data, list):
            if domain_data:
                table_data.append([
                    domain,
                    "",
                    ", ".join(domain_data)
                ])
            continue

        # -------- CASE 2: DOMAIN IS A DICT --------
        first_row = True

        for category, values in domain_data.items():

            # Nested dict (e.g., Databases -> SQL / NoSQL)
            if isinstance(values, dict):
                for subcat, subvals in values.items():
                    if subvals:
                        table_data.append([
                            domain if first_row else "",
                            f"{category} ({subcat})",
                            ", ".join(subvals)
                        ])
                        first_row = False

            # Normal list
            elif isinstance(values, list):
                if values:   # skip empty lists safely
                    table_data.append([
                        domain if first_row else "",
                        category,
                        ", ".join(values)
                    ])
                    first_row = False

    # Nothing to render
    if len(table_data) == 1:
        return y

    table = Table(
        table_data,
        colWidths=[90, 160, RIGHT_MARGIN - LEFT_MARGIN - 250]
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BG_DARK),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, SECTION),
        ("BACKGROUND", (0, 1), (-1, -1), TABLE_BG),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))

    table.wrapOn(c, PAGE_WIDTH, PAGE_HEIGHT)
    height = table._height

    if y - height < BOTTOM_MARGIN:
        y = start_new_page(c, name, contact)

    table.drawOn(c, LEFT_MARGIN, y - height)
    return y - height - 14


# ---------------- PROJECTS ----------------

def draw_projects(c, projects, y, name, contact):
    y = section_title(c, "Project Showcase", y, name, contact)

    for project in projects:
        y = draw_text(
            c,
            project["title"],
            LEFT_MARGIN,
            y,
            RIGHT_MARGIN - LEFT_MARGIN,
            name,
            contact,
            bold=True,
        )

        tech = ", ".join(project.get("technologies", []))
        if tech:
            y = draw_text(
                c,
                f"Technologies: {tech}",
                LEFT_MARGIN,
                y,
                RIGHT_MARGIN - LEFT_MARGIN,
                name,
                contact,
                size=9,
            )

        for point in project.get("points", []):
            y = draw_bullet(c, point, y, name, contact)

        y -= 8

    return y

# ---------------- MAIN ----------------

def render_resume_from_state(state, show_contact=True):
    global CURRENT_PAGE
    CURRENT_PAGE = 1   # ✅ MUST be first

    resume = state["resume"]
    name = resume["name"]
    contact = resume.get("contact", {}) if show_contact else None

    c = canvas.Canvas(output_path(name), pagesize=A4)

    header_height = draw_header(c, name, contact, CURRENT_PAGE)
    y = PAGE_HEIGHT - header_height - 30

    resume = state["resume"]
    name = resume["name"]
    contact = resume.get("contact", {}) if show_contact else None

    c = canvas.Canvas(output_path(name), pagesize=A4)

    header_height = draw_header(c, name, contact, CURRENT_PAGE)
    y = PAGE_HEIGHT - header_height - 30

    summary = " ".join(resume.get("summary", []))
    if summary:
        y = draw_text(c, summary, LEFT_MARGIN, y, RIGHT_MARGIN - LEFT_MARGIN, name, contact)
        y -= 10

    career = resume["sections"].get("Career Summary", [])
    if career:
        y = section_title(c, "Career Summary", y, name, contact)
        for point in career:
            y = draw_bullet(c, point, y, name, contact)

    skills = resume["sections"].get("Skillset", {})
    if skills:
        y = section_title(c, "Skillset", y, name, contact)
        y = draw_skillset_table(c, skills, y, name, contact)

    projects = resume["sections"].get("Project Showcase", [])
    if projects:
        y = draw_projects(c, projects, y, name, contact)

    education = resume["sections"].get("Education", [])
    if education:
        y = section_title(c, "Education", y, name, contact)
        for edu in education:
            y = draw_bullet(c, edu, y, name, contact)

    c.save()
    print("PDF generated successfully")


# ---------------- RUN ----------------

# Call render_resume_from_state(state)


# ---------------- SAMPLE STATE ----------------

state = {
    "resume": {
        "name": "Shetty Gaurav Jagadeesha",
        "sections": {
            "Career Summary": [
                "Designed, deployed, and maintained cloud-native infrastructure to support highly available and scalable applications.",
                "Automated CI/CD pipelines to improve deployment reliability and reduce release turnaround time.",
                "Managed containerized workloads using Docker and Kubernetes in production environments.",
                "Implemented infrastructure as code to standardize and version control cloud resources.",
                "Monitored systems and services to ensure uptime, performance, and rapid incident response.",
            ],
            "Education": [
                "B.E. in Artificial Intelligence and Machine Learning from Alvas Institute of Engineering and Technology",
                "PCMB (Physics, Chemistry, Mathematics, Biology) from Viveka PU College, Kota",
            ],
            "Project Showcase": [
                {
                    "title": "Cloud-Native CI/CD Platform",
                    "technologies": [
                        "AWS",
                        "Docker",
                        "Kubernetes",
                        "GitHub Actions",
                    ],
                    "points": [
                        "Built a fully automated CI/CD pipeline for containerized applications using GitHub Actions.",
                        "Containerized services with Docker and deployed them to Kubernetes clusters.",
                        "Implemented rolling deployments and rollback strategies to minimize downtime.",
                        "Integrated build, test, and deployment stages to ensure reliable releases.",
                    ],
                },
                {
                    "title": "Infrastructure as Code with Terraform",
                    "technologies": ["Terraform", "AWS", "EC2", "VPC"],
                    "points": [
                        "Provisioned cloud infrastructure using Terraform for repeatable and version-controlled deployments.",
                        "Designed VPCs, subnets, security groups, and EC2 instances using modular Terraform configurations.",
                        "Reduced manual configuration errors by enforcing infrastructure standards through code.",
                        "Enabled rapid environment setup for development and testing.",
                    ],
                },
                {
                    "title": "Monitoring and Logging Stack",
                    "technologies": ["Prometheus", "Grafana", "Docker"],
                    "points": [
                        "Set up centralized monitoring for containerized applications using Prometheus.",
                        "Built Grafana dashboards to visualize system metrics and application performance.",
                        "Configured alerting rules to detect failures and performance degradation early.",
                        "Improved operational visibility and reduced mean time to resolution.",
                    ],
                },
            ],
            "Skillset": {
                "DevOps": {
                    "CI / CD": ["GitHub Actions", "Jenkins"],
                    "Containerization & Orchestration": ["Docker", "Kubernetes"],
                    "Monitoring & Logging": ["Prometheus", "Grafana"],
                },
                "Cloud": {
                    "Cloud Platforms": ["AWS"],
                    "Cloud Services": ["EC2", "VPC", "IAM"],
                },
                "Backend": {
                    "Server Runtime": ["Node.js"],
                    "Databases": {"SQL": ["PostgreSQL"], "NoSQL": ["MongoDB"]},
                },
                "Tools": {
                    "Infrastructure as Code": ["Terraform"],
                    "Version Control": ["Git"],
                },
            },
        },
        "summary": [
            "DevOps-focused engineer with hands-on experience in cloud infrastructure, automation, and containerized systems.",
            "Skilled in building reliable CI/CD pipelines and managing Kubernetes-based deployments.",
            "Strong interest in infrastructure automation, monitoring, and scalable cloud-native architectures.",
        ],
        "contact": {
            "phone": "+91 9876543210",
            "email": "gaurav@example.com",
            "linkedin": "https://linkedin.com/in/gauravshetty",
            "github": "https://github.com/gauravshetty",
            "location": "Mangaluru, India",
        },
    }
}

# ---------------- RUN ----------------
# render_resume_from_state(state,True)

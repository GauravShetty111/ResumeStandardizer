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
HEADER_HEIGHT = 90

# ---------------- COLORS ----------------

BG_DARK = HexColor("#0A0F20")
PRIMARY = HexColor("#2155D5")
SECTION = HexColor("#0B3A3E")
TEXT = HexColor("#091448")
TABLE_BG = HexColor("#F7F9FC")

# ---------------- HEADER ----------------

def draw_header(c, name, logo_path="refernce/logoWhite.png"):
    c.setFillColor(BG_DARK)
    c.rect(0, PAGE_HEIGHT - HEADER_HEIGHT, PAGE_WIDTH, HEADER_HEIGHT, stroke=0, fill=1)

    # Logo
    if os.path.exists(logo_path):
        logo = ImageReader(logo_path)
        c.drawImage(
            logo,
            PAGE_WIDTH - RIGHT_MARGIN - 40,
            PAGE_HEIGHT - HEADER_HEIGHT + 10,
            width=80,
            height=64,
            mask="auto",
        )

    # Name (RIGHT ALIGNED, FIXED POSITION)
    c.setFont("Helvetica-Bold", 20)
    c.setFillColor(TABLE_BG)
    c.drawRightString(
        RIGHT_MARGIN,
        PAGE_HEIGHT - HEADER_HEIGHT + 55,
        name
    )

# ---------------- PAGE UTILS ----------------

def new_page(c, name):
    c.showPage()
    draw_header(c, name)
    return PAGE_HEIGHT - HEADER_HEIGHT - 30

# ---------------- TEXT HELPERS ----------------

def draw_text(c, text, x, y, max_width, size=10, bold=False, color=TEXT, name=None):
    font = "Helvetica-Bold" if bold else "Helvetica"
    c.setFont(font, size)
    c.setFillColor(color)

    lines = simpleSplit(text, font, size, max_width)
    for line in lines:
        if y < BOTTOM_MARGIN:
            y = new_page(c, name)
            c.setFont(font, size)
            c.setFillColor(color)
        c.drawString(x, y, line)
        y -= LINE_HEIGHT
    return y


def draw_bullet(c, text, y, name):
    font = "Helvetica"
    size = 10
    wrapped_lines = simpleSplit(text, font, size, RIGHT_MARGIN - LEFT_MARGIN - 14)
    required_height = len(wrapped_lines) * LINE_HEIGHT

    if y - required_height < BOTTOM_MARGIN:
        y = new_page(c, name)

    c.setFont("Helvetica-Bold", size)
    c.setFillColor(BG_DARK)
    c.drawString(LEFT_MARGIN, y, "•")

    c.setFont(font, size)
    c.setFillColor(TEXT)

    ty = y
    for line in wrapped_lines:
        c.drawString(LEFT_MARGIN + 14, ty, line)
        ty -= LINE_HEIGHT

    return y - required_height


def section_title(c, title, y, name):
    if y < BOTTOM_MARGIN + 30:
        y = new_page(c, name)

    y = draw_text(
        c,
        title.upper(),
        LEFT_MARGIN,
        y,
        RIGHT_MARGIN - LEFT_MARGIN,
        size=12,
        bold=True,
        color=SECTION,
        name=name
    )

    c.setStrokeColor(SECTION)
    c.setLineWidth(1)
    c.line(LEFT_MARGIN, y + 6, RIGHT_MARGIN, y + 6)
    return y - 14

# ---------------- CONTACT (TWO PER ROW) ----------------

def draw_clickable_text(c, text, url, x, y, size=9):
    c.setFont("Helvetica", size)
    c.setFillColor(TEXT)
    c.drawString(x, y, text)

    width = c.stringWidth(text, "Helvetica", size)
    if url:
        c.linkURL(url, (x, y, x + width, y + size + 2), relative=0)
    return width


def draw_contact_section(c, contact, y, name):
    size = 9
    col_gap = 40
    col_width = (RIGHT_MARGIN - LEFT_MARGIN) // 2
    items = []

    if contact.get("phone") and contact["phone"] != "None":
        items.append(("Phone", contact["phone"], f"tel:{contact['phone']}"))
    if contact.get("email") and contact["email"] != "None":
        items.append(("Email", contact["email"], f"mailto:{contact['email']}"))
    if contact.get("linkedin") and contact["linkedin"] != "None":
        items.append(("LinkedIn", contact["linkedin"], contact["linkedin"]))
    if contact.get("github") and contact["github"] != "None":
        items.append(("GitHub", contact["github"], contact["github"]))
    if contact.get("location") and contact["location"] != "None":
        items.append(("Location", contact["location"], None))

    x = LEFT_MARGIN
    count = 0

    for label, value, link in items:
        if y < BOTTOM_MARGIN + LINE_HEIGHT:
            y = new_page(c, name)

        label_text = f"{label}: "
        c.setFont("Helvetica-Bold", size)
        c.drawString(x, y, label_text)
        lw = c.stringWidth(label_text, "Helvetica-Bold", size)

        draw_clickable_text(c, value, link, x + lw, y, size)

        count += 1
        if count % 2 == 0:
            x = LEFT_MARGIN
            y -= LINE_HEIGHT
        else:
            x = LEFT_MARGIN + col_width + col_gap

    if count % 2 != 0:
        y -= LINE_HEIGHT

    return y

# ---------------- SKILLSET TABLE ----------------

def draw_skillset_table(c, skillset, y, name):
    table_data = [["Domain", "Category", "Skills"]]

    for domain, domain_data in skillset.items():
        if not isinstance(domain_data, dict):
            continue

        rows = []
        for cat, vals in domain_data.items():
            if isinstance(vals, dict):
                for sub, subvals in vals.items():
                    if subvals:
                        rows.append(["", f"{cat} ({sub})", ", ".join(subvals)])
            elif isinstance(vals, list) and vals:
                rows.append(["", cat, ", ".join(vals)])

        if not rows:
            continue

        rows[0][0] = domain
        table_data.extend(rows)

    if table_data[-1] == ["", "", ""]:
        table_data.pop()

    table = Table(table_data, colWidths=[90, 160, RIGHT_MARGIN - LEFT_MARGIN - 250])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), BG_DARK),
        ("TEXTCOLOR", (0,0), (-1,0), white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("GRID", (0,0), (-1,-1), 0.5, SECTION),
        ("BACKGROUND", (0,1), (-1,-1), TABLE_BG),
        ("FONTSIZE", (0,0), (-1,-1), 9),
    ]))

    table.wrapOn(c, RIGHT_MARGIN - LEFT_MARGIN, PAGE_HEIGHT)
    h = table._height

    if y - h < BOTTOM_MARGIN:
        y = new_page(c, name)

    table.drawOn(c, LEFT_MARGIN, y - h)
    return y - h - 14

# ---------------- MAIN RENDERER ----------------

def render_resume_from_state(state, show_contact=True):
    resume = state["resume"]
    name = resume["name"]
    contact = resume.get("contact", {})

    c = canvas.Canvas(f"{name.replace(' ', '_')}.pdf", pagesize=A4)
    draw_header(c, name)
    y = PAGE_HEIGHT - HEADER_HEIGHT - 30

    # Summary
    summary = " ".join(resume.get("summary", []))
    if summary:
        y = draw_text(c, summary, LEFT_MARGIN, y, RIGHT_MARGIN - LEFT_MARGIN, name=name)
        y -= 16

    # Contact
    if show_contact and contact:
        y = section_title(c, "Contact", y, name)
        y = draw_contact_section(c, contact, y, name)

    # Career Summary
    career = resume["sections"].get("Career Summary", [])
    if career:
        y = section_title(c, "Career Summary", y, name)
        for p in career:
            y = draw_bullet(c, p, y, name)

    # Skillset
    skills = resume["sections"].get("Skillset", {})
    if skills:
        y = section_title(c, "Skillset", y, name)
        y = draw_skillset_table(c, skills, y, name)

    # Projects
    projects = resume["sections"].get("Project Showcase", [])
    if projects:
        y = section_title(c, "Project Showcase", y, name)
        for proj in projects:
            y = draw_text(c, proj["title"], LEFT_MARGIN, y, RIGHT_MARGIN - LEFT_MARGIN, bold=True, name=name)
            y = draw_text(c, "Technologies: " + ", ".join(proj["technologies"]), LEFT_MARGIN, y, RIGHT_MARGIN - LEFT_MARGIN, name=name)
            for pt in proj["points"]:
                y = draw_bullet(c, pt, y, name)

    # Education
    edu = resume["sections"].get("Education", [])
    if edu:
        y = section_title(c, "Education", y, name)
        for e in edu:
            y = draw_bullet(c, e, y, name)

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
render_resume_from_state(state,True)

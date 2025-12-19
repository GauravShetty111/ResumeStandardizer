from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import simpleSplit, ImageReader
from reportlab.platypus import Table, TableStyle
from datetime import datetime
import os
from reportlab.platypus import Paragraph
from reportlab.lib.styles import getSampleStyleSheet

# ---------------------------HELPERFunc-------------

styles = getSampleStyleSheet()

def link_paragraph(text, url):
    return Paragraph(
        f'<link href="{url}" color="blue">{text}</link>',
        styles["Normal"]
    )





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
TABLE_BG = HexColor("#F7F9FC")

# ---------------- PAGE UTILS ----------------


def new_page(c):
    c.showPage()
    draw_header(c)
    return PAGE_HEIGHT - HEADER_HEIGHT - 30


# ---------------- TEXT HELPERS ----------------


def draw_text(c, text, x, y, max_width, size=10, bold=False, color=TEXT):
    font = "Helvetica-Bold" if bold else "Helvetica"
    c.setFont(font, size)
    c.setFillColor(color)

    lines = simpleSplit(text, font, size, max_width)

    for line in lines:
        if y < BOTTOM_MARGIN:
            y = new_page(c)
            c.setFont(font, size)
            c.setFillColor(color)

        c.drawString(x, y, line)
        y -= LINE_HEIGHT

    return y


def draw_bullet(c, text, y):
    font = "Helvetica"
    size = 10

    wrapped_lines = simpleSplit(text, font, size, RIGHT_MARGIN - LEFT_MARGIN - 14)

    required_height = len(wrapped_lines) * LINE_HEIGHT

    # 🔒 Ensure bullet + text stay together
    if y - required_height < BOTTOM_MARGIN:
        y = new_page(c)

    # Draw bullet
    c.setFont("Helvetica-Bold", size)
    c.setFillColor(BG_DARK)
    c.drawString(LEFT_MARGIN, y, "•")

    # Draw text
    c.setFont(font, size)
    c.setFillColor(TEXT)

    text_y = y
    for line in wrapped_lines:
        c.drawString(LEFT_MARGIN + 14, text_y, line)
        text_y -= LINE_HEIGHT

    return y - required_height


def section_title(c, title, y):
    if y < BOTTOM_MARGIN + 30:
        y = new_page(c)

    y = draw_text(
        c,
        title.upper(),
        LEFT_MARGIN,
        y,
        RIGHT_MARGIN - LEFT_MARGIN,
        size=12,
        bold=True,
        color=SECTION,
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
    c.setFillColor(BG_DARK)
    c.rect(0, PAGE_HEIGHT - HEADER_HEIGHT, PAGE_WIDTH, HEADER_HEIGHT, stroke=0, fill=1)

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


# ------------Contact Details--------------------


def draw_clickable_text(c, text, url, x, y, size=9, color=TEXT):
    c.setFont("Helvetica", size)
    c.setFillColor(color)
    c.drawString(x, y, text)

    width = c.stringWidth(text, "Helvetica", size)
    height = size + 2

    if url:
        c.linkURL(url, (x, y, x + width, y + height), relative=0)

    return width



def draw_contact_section(c, contact, y):
    size = 9
    row_gap = LINE_HEIGHT
    col_gap = 40
    max_width = RIGHT_MARGIN - LEFT_MARGIN
    col_width = max_width // 2

    items = []

    if contact.get("phone"):
        items.append(("Phone", contact["phone"], f"tel:{contact['phone']}"))

    if contact.get("email"):
        items.append(("Email", contact["email"], f"mailto:{contact['email']}"))

    if contact.get("linkedin"):
        items.append(("LinkedIn", contact["linkedin"], contact["linkedin"]))

    if contact.get("github"):
        items.append(("GitHub", contact["github"], contact["github"]))

    if contact.get("location"):
        items.append(("Location", contact["location"], None))

    x_start = LEFT_MARGIN
    x = x_start
    count = 0

    for label, value, link in items:
        if y < BOTTOM_MARGIN + LINE_HEIGHT:
            y = new_page(c)

        label_text = f"{label}: "
        c.setFont("Helvetica-Bold", size)
        c.setFillColor(TEXT)
        c.drawString(x, y, label_text)

        label_width = c.stringWidth(label_text, "Helvetica-Bold", size)

        draw_clickable_text(
            c,
            value,
            link,
            x + label_width,
            y,
            size=size,
            color=TEXT
        )

        count += 1

        if count % 2 == 0:
            x = x_start
            y -= row_gap
        else:
            x = x_start + col_width + col_gap

    # Move y down if odd number of items
    if count % 2 != 0:
        y -= row_gap

    return y

# ---------------- SKILLSET TABLE ----------------


def draw_skillset_table(c, skillset, y):
    table_data = [["Domain", "Category", "Skills"]]

    for domain, domain_data in skillset.items():
        if not isinstance(domain_data, dict):
            continue

        domain_rows = []

        for category, values in domain_data.items():
            if isinstance(values, dict):
                for subcat, subvals in values.items():
                    if subvals:
                        domain_rows.append(
                            ["", f"{category} ({subcat})", ", ".join(subvals)]
                        )
            elif isinstance(values, list) and values:
                domain_rows.append(["", category, ", ".join(values)])

        if not domain_rows:
            continue

        domain_rows[0][0] = domain
        table_data.extend(domain_rows)
        table_data.append(["", "", ""])

    if table_data[-1] == ["", "", ""]:
        table_data.pop()

    table = Table(table_data, colWidths=[90, 160, RIGHT_MARGIN - LEFT_MARGIN - 250])

    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), BG_DARK),
                ("TEXTCOLOR", (0, 0), (-1, 0), white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("GRID", (0, 0), (-1, -1), 0.5, SECTION),
                ("BACKGROUND", (0, 1), (-1, -1), TABLE_BG),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )

    table.wrapOn(c, RIGHT_MARGIN - LEFT_MARGIN, PAGE_HEIGHT)
    table_height = table._height

    if y - table_height < BOTTOM_MARGIN:
        y = new_page(c)

    table.drawOn(c, LEFT_MARGIN, y - table_height)
    return y - table_height - 14


# ---------------- MAIN RENDERER ----------------


def render_resume_from_state(state,show_contact):
    resume = state["resume"]
    c = canvas.Canvas(output_path(resume["name"]), pagesize=A4)
    contact = resume.get("contact", {})
    draw_header(c)
    y = PAGE_HEIGHT - HEADER_HEIGHT - 30

    # Name
    y = draw_text(
        c,
        resume["name"],
        LEFT_MARGIN,
        y,
        RIGHT_MARGIN - LEFT_MARGIN,
        size=20,
        bold=True,
        color=PRIMARY,
    )
    y -= 16

    # Summary (single paragraph)
    summary_lines = resume.get("summary", [])
    if summary_lines:
        summary_text = " ".join(summary_lines)
        y = draw_text(c, summary_text, LEFT_MARGIN, y, RIGHT_MARGIN - LEFT_MARGIN)
        y -= 16

    # Career Summary
    career = resume["sections"].get("Career Summary", [])
    if career:
        y = section_title(c, "Career Summary", y)
        for point in career:
            y = draw_bullet(c, point, y)
            y -= 4

    y -= 10

    if show_contact and contact:
        y = section_title(c, "Contact", y)
        y = draw_contact_section(c, contact, y)



    # Skillset
    skills = resume["sections"].get("Skillset", {})
    if skills:
        y = section_title(c, "Skillset", y)
        y = draw_skillset_table(c, skills, y)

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
                color=BG_DARK,
            )
            y = draw_text(
                c,
                "Technologies: " + ", ".join(project["technologies"]),
                LEFT_MARGIN,
                y,
                RIGHT_MARGIN - LEFT_MARGIN,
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

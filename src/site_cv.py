from __future__ import annotations

"""Build and expose the reviewed canonical public CV used by every website download CTA."""

from pathlib import Path
from io import BytesIO
from PIL import Image, ImageOps

from fpdf import FPDF

import site_assets
from career_facts import (
    CERTIFICATIONS_URL,
    IBM_DATES,
    IBM_TITLE,
    KIMBERLY_DATES,
    KIMBERLY_SCOPE,
    KIMBERLY_TITLE,
    MSX_COMPANY,
    MSX_CONTEXT,
    MSX_PUBLIC_DATES,
    MSX_ROADMAP,
    MSX_TITLE,
    PORTFOLIO_CV_URL,
    PRESENCE_URL,
    PROFILE_AI_LEADERSHIP_YEARS,
    PROFILE_TECH_YEARS,
    SELECTED_CREDENTIALS,
    VOLVO_AI_INITIATIVES,
    VOLVO_AI_LEARNING_SESSIONS,
    VOLVO_CURRENT_DATES,
    VOLVO_CURRENT_TITLE,
    VOLVO_SENIOR_AI_DATES,
    VOLVO_SENIOR_AI_TITLE,
    VOLVO_WORKFLOW_SCOPE,
)

ACCENT = (184, 97, 52)  # Portfolio copper
TEXT = (17, 21, 27)
MUTED = (82, 97, 116)
RULE = (221, 215, 205)
HERO_BLACK = (0, 0, 0)
HERO_COPPER = (240, 192, 157)
HERO_MUTED = (211, 218, 227)

LINKEDIN_DISPLAY = "LinkedIn Profile"
LINKEDIN_URL = "https://www.linkedin.com/in/jairribeiro"
CV_SITE_DISPLAY = "AI & Data Portfolio"
CV_SITE_URL = PORTFOLIO_CV_URL
CERTIFICATIONS_DISPLAY = "View additional certifications and credentials"
PRESENCE_DISPLAY = "Explore speaking and thought leadership"
CV_FILENAME = "Jair_Ribeiro_CV.pdf"

IMPACT_METRICS = (
    ("80+", "AI portfolio opportunities", "Ranked on value, feasibility, readiness, reusability and risk."),
    ("100+", "AI initiatives", "Initiatives, PoCs and projects shaped across enterprise AI roles."),
    ("4,000+", "Analytics users", "Premium analytics capacity owned end to end."),
    ("100+", "AI learning activities", "Hands-on sessions, workshops and hackathons delivered internationally."),
)


class _CVPDF(FPDF):
    def footer(self) -> None:
        self.set_y(-10)
        self.set_font("DejaVu", "", 6.8)
        self.set_text_color(136, 151, 162)
        self.cell(0, 4, "Jair Ribeiro | Enterprise AI & Data Leadership")
        self.set_y(-10)
        self.cell(0, 4, f"{self.page_no()} / 2", align="R")


def build_public_cv(records: list | None = None) -> bytes:
    def capture(kind, *values):
        if records is not None:
            records.append((kind, *values))
    pdf = _CVPDF(format="A4")
    pdf.set_auto_page_break(auto=False)
    pdf.set_margins(16, 13, 16)
    pdf.add_font("DejaVu", "", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    pdf.add_font("DejaVu", "B", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    pdf.add_font("Editorial", "", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf")

    def top_rule() -> None:
        pdf.set_draw_color(*ACCENT)
        pdf.set_line_width(0.55)
        pdf.line(16, 7.5, 194, 7.5)

    def section(title: str, before: float = 3.2) -> None:
        capture('section', title)
        pdf.ln(before)
        pdf.set_font("DejaVu", "B", 8.15)
        pdf.set_text_color(*ACCENT)
        pdf.cell(0, 4.35, title.upper(), new_x="LMARGIN", new_y="NEXT")
        y = pdf.get_y() + 0.2
        pdf.set_draw_color(*RULE)
        pdf.set_line_width(0.2)
        pdf.line(16, y, 194, y)
        pdf.set_y(y + 2.15)

    def body(
        text: str,
        size: float = 8.25,
        line: float = 4.25,
        color: tuple[int, int, int] = TEXT,
        bold: bool = False,
    ) -> None:
        capture('body', text)
        pdf.set_x(16)
        pdf.set_font("DejaVu", "B" if bold else "", size)
        pdf.set_text_color(*color)
        pdf.multi_cell(178, line, text, new_x="LMARGIN", new_y="NEXT")

    def bullet(text: str, size: float = 7.9, line: float = 4.02) -> None:
        pdf.set_x(18)
        pdf.set_font("DejaVu", "", size)
        pdf.set_text_color(*TEXT)
        pdf.multi_cell(176, line, f"• {text}", new_x="LMARGIN", new_y="NEXT")

    def role(
        title: str,
        company: str,
        dates: str,
        location: str,
        bullets: list[str],
        company_context: str | None = None,
        mandate: str | None = None,
    ) -> None:
        capture('role', title, company, dates, location, bullets, company_context, mandate)
        pdf.set_x(16)
        pdf.set_font("DejaVu", "B", 8.9)
        pdf.set_text_color(*TEXT)
        pdf.write(4.55, f"{title} | ")
        pdf.set_text_color(*ACCENT)
        pdf.write(4.55, company)
        pdf.ln(4.6)
        pdf.set_font("DejaVu", "", 7.45)
        pdf.set_text_color(*MUTED)
        pdf.cell(0, 3.75, f"{dates} | {location}", new_x="LMARGIN", new_y="NEXT")
        if company_context:
            pdf.set_font("DejaVu", "", 7.35)
            pdf.set_text_color(*MUTED)
            pdf.multi_cell(178, 3.65, company_context, new_x="LMARGIN", new_y="NEXT")
        if mandate:
            pdf.set_x(16)
            pdf.set_font("DejaVu", "", 7.7)
            pdf.set_text_color(*MUTED)
            pdf.multi_cell(178, 3.85, "Mandate: " + mandate, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(0.25)
        for item in bullets:
            bullet(item)
        pdf.ln(1.05)

    def earlier(title: str, company: str, dates: str) -> None:
        capture('earlier', title, company, dates)
        pdf.set_x(16)
        pdf.set_font("DejaVu", "", 7.65)
        pdf.set_text_color(*TEXT)
        pdf.multi_cell(178, 3.88, f"{title} | {company} | {dates}", new_x="LMARGIN", new_y="NEXT")

    # Page 1: the homepage's black studio portrait treatment, adapted to A4.
    # A print-friendly white body preserves the established two-page format.
    pdf.add_page()
    pdf.set_fill_color(*HERO_BLACK)
    pdf.rect(0, 0, 210, 46, style="F")
    portrait = Path(__file__).resolve().parents[1] / "images" / "jair-home-studio-portrait.webp"
    # Blend the real photograph pixels into the black field; no seam, tint
    # or geometric distortion. The original photograph is never modified.
    with Image.open(portrait) as source:
        image = ImageOps.fit(source.convert("RGB"), (720, 720), method=Image.Resampling.LANCZOS, centering=(0.5, 0.30))
    mask = Image.new("L", image.size, 255)
    ramp = Image.new("L", (720, 1), 255)
    ramp.putdata([min(255, round(255 * x / 115)) for x in range(720)])
    mask = ramp.resize(image.size)
    blended = Image.composite(image, Image.new("RGB", image.size, HERO_BLACK), mask)
    encoded = BytesIO()
    blended.save(encoded, format="JPEG", quality=94, subsampling=0)
    encoded.seek(0)
    pdf.image(encoded, x=164, y=0, w=46, h=46)
    pdf.set_xy(16, 5.6)
    pdf.set_font("Editorial", "", 25)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(145, 10.2, "Jair Ribeiro", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("DejaVu", "B", 10.2)
    pdf.set_text_color(*HERO_COPPER)
    pdf.cell(145, 5.1, "Enterprise AI & Data Leader", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("DejaVu", "", 7.6)
    pdf.set_text_color(*HERO_MUTED)
    pdf.cell(145, 4.1, "Strategy | Operating models | Governance | Adoption | Business value", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(0.9)
    pdf.cell(145, 4.0, "Gothenburg, Sweden | jair@jairribeiro.com | +46 76 761 21 58", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(145, 4.0, "Based in Gothenburg | Leadership opportunities across Sweden", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(*HERO_COPPER)
    linkedin_w = pdf.get_string_width(LINKEDIN_DISPLAY) + 1
    sep_w = pdf.get_string_width(" | ") + 1
    pdf.cell(linkedin_w, 4.0, LINKEDIN_DISPLAY, link=LINKEDIN_URL)
    pdf.cell(sep_w, 4.0, " | ")
    pdf.cell(0, 4.0, CV_SITE_DISPLAY, link=CV_SITE_URL, new_x="LMARGIN", new_y="NEXT")
    pdf.set_fill_color(*ACCENT)
    pdf.rect(0, 46, 210, 0.8, style="F")
    # Employer-neutral proof strip, matching the approved website language.
    # This is presentation-only; the ATS version continues to use role records.
    top = 46.8
    height = 22
    pdf.set_fill_color(11, 18, 32)
    pdf.rect(0, top, 210, height, style="F")
    width = 178 / len(IMPACT_METRICS)
    for i, (number, label, description) in enumerate(IMPACT_METRICS):
        x = 16 + i * width
        if i:
            pdf.set_draw_color(51, 67, 87)
            pdf.set_line_width(0.2)
            pdf.line(x, top + 3, x, top + height - 3)
        pdf.set_xy(x + 2, top + 1.5)
        pdf.set_font("Editorial", "", 16)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(width - 4, 6.5, number)
        pdf.set_xy(x + 2, top + 8.3)
        pdf.set_font("DejaVu", "B", 7.0)
        pdf.set_text_color(*HERO_COPPER)
        pdf.cell(width - 4, 3.5, label)
        pdf.set_xy(x + 2, top + 12)
        pdf.set_font("DejaVu", "", 6.7)
        pdf.set_text_color(*HERO_MUTED)
        pdf.multi_cell(width - 4, 2.85, description, new_x="LEFT", new_y="NEXT")
        if pdf.get_y() > top + height:
            raise ValueError(f"Impact metric exceeds its box: {label}")
    pdf.set_y(top + height + 1)

    section("Professional Summary", 3.25)
    body(
        "Enterprise AI & Data leader with over two decades in technology and a decade working with AI, since IBM Watson in 2016. Brings the enterprise perspective to strategy, investment decisions, product development, governance and adoption. Leads through business managers, engineering leaders and multidisciplinary teams, connecting strategic priorities with enterprise operations.",
        size=8.2,
        line=4.15,
    )

    section("Core Competencies", 2.8)
    body(
        "Enterprise AI Strategy | AI & Data Operating Models / CoEs | AI Governance & Responsible AI | Data Governance & Trusted Data | AI Portfolio Prioritization & Value Realization",
        size=7.7,
        line=3.9,
    )
    pdf.ln(0.3)
    body(
        "AI Literacy, Adoption & Workflow Change | Data & Analytics Leadership | GenAI & Agent Development / Orchestration | Matrix Leadership | Engineering & Technical Delivery | Executive Stakeholder Management",
        size=7.7,
        line=3.9,
    )

    section("Professional Experience", 2.8)
    role(
        MSX_TITLE,
        MSX_COMPANY,
        MSX_PUBLIC_DATES,
        "Göteborg, Sweden",
        [
            "Directed an 80+ AI opportunity portfolio, setting assessment and prioritization criteria and leading requirements, design and development work with business and engineering teams; opportunities were evaluated for value, feasibility, readiness, reusability and risk.",
            f"Delivered a seven-pillar assessment and {MSX_ROADMAP} roadmap, with governance checkpoints, decision roles, data stewardship and AI Champions foundations for distributed ownership.",
        ],
        company_context=MSX_CONTEXT,
        mandate="Steered enterprise AI priorities through business managers, engineering leaders and teams across Value Streams; set common governance and delivery expectations.",
    )

    role(
        VOLVO_CURRENT_TITLE,
        "Volvo Group / Volvo Trucks",
        VOLVO_CURRENT_DATES,
        "Göteborg, Sweden",
        [
            "Led and managed GenAI prototype requirements, development and testing with developers and IT, including a multilingual Customer Interview Analyzer for product-owner review.",
            f"Shaped Microsoft 365 Copilot, agent and AI opportunities for {VOLVO_WORKFLOW_SCOPE}, bringing Digital & IT, legal and compliance into requirements and review.",
            "Owned the Premium analytics capacity (Power BI Premium) end to end, covering technical and business responsibilities and serving 4,000+ users.",
            f"Across two Volvo AI roles, shaped business requirements and stakeholder work for {VOLVO_AI_INITIATIVES} AI initiatives, PoCs and projects at varied stages.",
        ],
        mandate="Led commercial AI and analytics through business managers, engineering leaders and technical teams, with exposure to connected-vehicle operations.",
    )

    role(
        KIMBERLY_TITLE,
        "Kimberly-Clark",
        KIMBERLY_DATES,
        "Kraków, Poland",
        [
            "Led Europe, Middle East and Africa (EMEA) AI and Data Science value discovery, reporting directly to the Chief Data & Analytics Officer; made business problems, expected value and feasibility explicit before technical solution selection.",
            f"Worked across {KIMBERLY_SCOPE} to compare opportunities against business readiness, data conditions and delivery considerations.",
        ],
        mandate="Helped EMEA functions evaluate AI opportunities against business priorities, readiness and data conditions.",
    )

    role(
        VOLVO_SENIOR_AI_TITLE,
        "Volvo Group",
        VOLVO_SENIOR_AI_DATES,
        "Wroclaw, Poland",
        [
            "Translated cross-regional business needs into AI use cases, product scope and delivery decisions, coordinating business requirements and CoE specialists.",
            f"Delivered {VOLVO_AI_LEARNING_SESSIONS} hands-on AI learning sessions, workshops and hackathons to international teams, building shared understanding and supporting adoption.",
        ],
        mandate="Connected enterprise AI demand, stakeholders and CoE specialists while building practical AI literacy.",
    )

    if pdf.get_y() > 281:
        raise ValueError(f"Executive CV page one content exceeds safe area: {pdf.get_y():.1f} mm")

    # Page 2: compact continuation of the same portfolio identity.
    pdf.add_page()
    pdf.set_fill_color(*HERO_BLACK)
    pdf.rect(0, 0, 210, 24, style="F")
    pdf.set_xy(16, 6)
    pdf.set_font("Editorial", "", 15)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 6.5, "Jair Ribeiro", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("DejaVu", "B", 8.4)
    pdf.set_text_color(*HERO_COPPER)
    pdf.cell(0, 4.5, "Enterprise AI & Data Leader", new_x="LMARGIN", new_y="NEXT")
    pdf.set_fill_color(*ACCENT)
    pdf.rect(0, 24, 210, 0.8, style="F")
    pdf.set_y(26)

    section("Professional Experience", 3.0)

    role(
        IBM_TITLE,
        "IBM",
        IBM_DATES,
        "Wroclaw, Poland",
        [
            "Built on AI experience begun with IBM Watson in Poland in 2016, advising sales teams and shaping cognitive and AI solutions.",
            "Applied IBM Design Thinking to customer problems; enterprise IT and cloud experience spans Azure, AWS and Databricks.",
        ],
    )

    section("Earlier Career", 2.5)
    earlier("Infrastructure Services Solution Manager", "IBM", "Jul 2016 - Jul 2017")
    earlier("Project Manager (concurrent IBM assignment)", "IBM", "Apr 2017 - Aug 2017")
    earlier("IT&C Manager / Senior IT Engineer / IT Project Manager", "Hewlett Packard Enterprise", "Jan 2013 - Jul 2016")
    earlier("Founder, ICT Manager", "Imprendo Consulting", "Mar 2012 - Apr 2013")
    earlier("Information Technology System Administrator", "CityLife S.p.A", "Jun 2009 - Mar 2012")
    earlier("Application Testing & Documentation", "AXA Assicurazioni", "Mar 2009 - May 2009")
    earlier("IT System Administrator", "PeopleLab Srl", "May 2007 - Apr 2009")

    section("Education", 2.45)
    body(
        "Selinus University of Sciences and Literature | Master of Science (MSc), Artificial Intelligence | Oct 2025 - Jun 2026",
        size=7.7,
        line=3.85,
    )
    body(
        "Research focus: Responsible AI Adoption in Global Enterprises",
        size=7.55,
        line=3.8,
        color=MUTED,
    )
    pdf.ln(0.35)
    body(
        "Massachusetts Institute of Technology - edX | MicroMasters program, Statistics and Data Science",
        size=7.7,
        line=3.85,
    )
    body(
        "Massachusetts Institute of Technology | Minds and Machines - Philosophy & Ethics",
        size=7.7,
        line=3.85,
    )
    pdf.ln(0.4)
    # Keep the compact CV selection sourced from the canonical credential list.
    selected_credentials = (
        f"{SELECTED_CREDENTIALS[0]} | {SELECTED_CREDENTIALS[1]} - Microsoft | "
        f"{SELECTED_CREDENTIALS[2]} - University of Michigan"
    )
    body(
        f"Selected credentials: {selected_credentials}",
        size=7.25,
        line=3.65,
        color=MUTED,
    )
    pdf.ln(0.45)
    pdf.set_x(16)
    pdf.set_font("DejaVu", "", 7.55)
    pdf.set_text_color(*ACCENT)
    pdf.cell(
        pdf.get_string_width(CERTIFICATIONS_DISPLAY),
        3.85,
        CERTIFICATIONS_DISPLAY,
        link=CERTIFICATIONS_URL,
        new_x="LMARGIN",
        new_y="NEXT",
    )

    section("Languages", 2.45)
    body(
        "English C2 | Italian Native | Portuguese Native | Spanish B2 | Polish B1 | Swedish A2 | French A2",
        size=7.65,
        line=3.8,
    )

    section("Operating Perspective", 2.45)
    body(
        "Value before technology: make the business problem, expected value and feasibility explicit before choosing a solution. Assess AI opportunities on value, feasibility, readiness, reusability and risk.",
        size=7.7, line=3.85,
    )
    body(
        "Governance for scale: define common standards, decision roles, data stewardship and AI Champions foundations so business teams can take ownership without losing control.",
        size=7.7, line=3.85,
    )
    body(
        "Business ownership: AI creates lasting value when business teams can use it, operate it and own the outcome.",
        size=7.7, line=3.85,
    )

    section("Publications & Recognition", 2.45)
    body(
        "Thinkers360 Top 50 Global Thought Leaders on Emerging Technology | 2023",
        size=7.5,
        line=3.8,
    )
    body(
        "Leading in the AI Enterprise | Article series on AI strategy, ROI, operating models, governance, data readiness, workforce redesign, talent and adoption.",
        size=7.5,
        line=3.8,
    )
    body(
        "AI Governance Is Not About Control. It Is About Scale. | Digital First Magazine, 2026",
        size=7.5,
        line=3.8,
    )
    body(
        "How to Implement an Effective AI Strategy in Your Business | Publication on practical enterprise AI strategy.",
        size=7.5,
        line=3.8,
    )
    pdf.ln(0.45)
    pdf.set_x(16)
    pdf.set_font("DejaVu", "", 7.55)
    pdf.set_text_color(*ACCENT)
    pdf.cell(
        pdf.get_string_width(PRESENCE_DISPLAY),
        3.85,
        PRESENCE_DISPLAY,
        link=PRESENCE_URL,
        new_x="LMARGIN",
        new_y="NEXT",
    )

    if pdf.get_y() > 281:
        raise ValueError(f"Executive CV page two content exceeds safe area: {pdf.get_y():.1f} mm")
    pdf.set_title("Jair Ribeiro - Enterprise AI & Data Leader")
    pdf.set_author("Jair Ribeiro")
    pdf.set_subject("Curriculum Vitae")
    return bytes(pdf.output())


# The PDF builder above runs only in CI to refresh the committed static CV.
# At application runtime this module reads the approved PDF; it must not
# regenerate or overwrite the downloadable artifact.
ROOT = Path(__file__).resolve().parents[1]
STATIC_DIR = ROOT / "static"
CV_PATH = STATIC_DIR / CV_FILENAME
if not CV_PATH.is_file():
    raise FileNotFoundError(f"Approved public CV is missing: {CV_PATH}")
CV_BYTES = CV_PATH.read_bytes()

site_assets.CV_BYTES = CV_BYTES
site_assets.CV_URI = f"app/static/{CV_FILENAME}"

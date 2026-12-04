from __future__ import annotations

"""The native CV page presents the complete editorial profile and three PDF choices.

The editorial source and scoped fragment are repository-backed so the site
can render the complete HTML design without a nested iframe. Only approved
static PDFs are offered to visitors; existing CVs remain untouched.
"""

from pathlib import Path
from html import escape

from site_assets import CV_URI
from site_components import nav, footer, CV_DOWNLOAD_NAME

STATIC = Path(__file__).resolve().parents[1] / "static"
EDITORIAL_FRAGMENT = STATIC / "Jair_Ribeiro_CV_Leadership_Perspective_Fragment.html"
LEADERSHIP_PDF = "Jair_Ribeiro_CV_Leadership_Perspective.pdf"


def cv_downloads() -> str:
    if not EDITORIAL_FRAGMENT.is_file():
        raise FileNotFoundError(f"Editorial CV fragment missing: {EDITORIAL_FRAGMENT}")

    # The source fragment has a scoped stylesheet and *no* JavaScript. Keeping
    # the content in the native site document preserves nav, site analytics,
    # responsive behavior and continuous scrolling.
    editorial = EDITORIAL_FRAGMENT.read_text(encoding="utf-8")
    shortcut = (
        '<style>.site .cv-format-shortcut{display:flex;justify-content:center;'
        'background:#26221e;padding:10px 20px 14px;'
        'border-top:1px solid rgba(198,154,85,.22)}'
        '.site .cv-format-shortcut a{font-size:13px;font-weight:650;'
        'color:#e9cf9d!important;text-decoration:underline;text-underline-offset:4px}'
        '.site #cv-downloads{scroll-margin-top:84px}</style>'
        '<div class="cv-format-shortcut" data-analytics-section="cv-profile-shortcut">'
        '<a class="btn text" href="#cv-downloads" target="_self" '
        'data-hq-event="cv_choices_profile_shortcut">Jump to the three PDF formats ↓</a></div>'
    )
    editorial = editorial.replace("</header>", "</header>" + shortcut, 1)

    def pdf_link(filename: str, label: str, event: str, primary: bool = False) -> str:
        if not (STATIC / filename).is_file():
            return (
                '<span class="cv-pending" role="status">PDF being prepared.</span>'
            )
        href = CV_URI if filename == CV_DOWNLOAD_NAME else f"app/static/{filename}"
        klass = "cv-download-btn cv-download-btn-primary" if primary else "cv-download-btn"
        return (
            f'<a class="{klass}" href="{escape(href, quote=True)}" '
            f'download="{escape(filename, quote=True)}" '
            f'data-hq-event="{escape(event, quote=True)}">'
            f'{escape(label)} <span aria-hidden="true">↓</span></a>'
        )

    leadership = pdf_link(
        LEADERSHIP_PDF,
        "Download leadership perspective PDF",
        "cv_download_leadership_perspective_pdf",
        primary=True,
    )
    executive = pdf_link(
        CV_DOWNLOAD_NAME, "Download executive PDF", "cv_download_executive_pdf"
    )
    recruitment = pdf_link(
        "Jair_Ribeiro_CV_ATS.pdf",
        "Download recruitment PDF",
        "cv_download_ats_pdf",
    )

    downloads = f"""
<style>
.site #cv-downloads {{
    background:#f6f3ed;color:#1c1814;
    border-top:1px solid #d9d2c7;
    padding:clamp(54px,7vw,86px) 20px;
    font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
}}
.site #cv-downloads .cv-download-inner {{max-width:1180px;margin:0 auto}}
.site #cv-downloads .cv-download-kicker {{
    color:#a9803f;text-transform:uppercase;letter-spacing:.23em;
    font-size:11px;font-weight:650;margin:0 0 14px;
}}
.site #cv-downloads h2 {{
    font:400 clamp(30px,4vw,47px)/1.14 Fraunces,Georgia,serif;
    letter-spacing:-.02em;color:#1c1814;margin:0 0 14px;
}}
.site #cv-downloads .cv-download-intro {{
    max-width:790px;color:#6b635a;font-size:15px;line-height:1.75;margin:0 0 34px;
}}
.site #cv-downloads .cv-format-grid {{
    display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;
}}
.site #cv-downloads .cv-format-card {{
    min-width:0;display:flex;flex-direction:column;
    background:#fffdf9;border:1px solid #d9d2c7;
    border-radius:4px;padding:clamp(22px,2.4vw,29px);
    box-shadow:0 4px 14px rgba(28,24,20,.035);
}}
.site #cv-downloads .cv-format-card-featured {{
    background:linear-gradient(155deg,#302a23,#211d19);border-color:#3a3128;color:#f6f3ed;
}}
.site #cv-downloads .cv-format-label {{
    text-transform:uppercase;letter-spacing:.16em;
    font:600 10px/1.5 "IBM Plex Mono",monospace;color:#a9803f;
    margin:0 0 18px;
}}
.site #cv-downloads .cv-format-card-featured .cv-format-label {{color:#c69a55}}
.site #cv-downloads .cv-format-card h3 {{
    color:#1c1814;font:500 clamp(22px,2.2vw,27px)/1.18 Fraunces,Georgia,serif;
    letter-spacing:-.01em;margin:0 0 13px;
}}
.site #cv-downloads .cv-format-card-featured h3 {{color:#f6f3ed}}
.site #cv-downloads .cv-format-card p {{
    font-size:14px;line-height:1.65;color:#6b635a;margin:0 0 15px;
}}
.site #cv-downloads .cv-format-card-featured p {{color:#cfc6ba}}
.site #cv-downloads .cv-format-purpose {{
    margin-top:auto!important;padding-top:13px;border-top:1px solid #d9d2c7;
}}
.site #cv-downloads .cv-format-card-featured .cv-format-purpose {{
    border-color:rgba(255,255,255,.16);
}}
.site #cv-downloads .cv-format-purpose b {{color:#2e2a26}}
.site #cv-downloads .cv-format-card-featured .cv-format-purpose b {{color:#e9cf9d}}
.site #cv-downloads .cv-format-action {{padding-top:18px}}
.site #cv-downloads .cv-download-btn {{
    display:inline-flex;align-items:center;justify-content:space-between;gap:14px;
    padding:12px 15px;min-height:45px;width:100%;text-align:left;
    border:1px solid #a9803f;border-radius:3px;
    font-size:12px;font-weight:700;line-height:1.35;
    text-decoration:none!important;background:transparent;color:#4e3822!important;
}}
.site #cv-downloads .cv-download-btn:hover {{background:#efe9df}}
.site #cv-downloads .cv-download-btn-primary {{
    background:#c69a55;border-color:#c69a55;color:#201a15!important;
}}
.site #cv-downloads .cv-download-btn-primary:hover {{background:#dab072}}
.site #cv-downloads .cv-download-btn span {{font-size:18px}}
.site #cv-downloads .cv-pending {{display:block;font-size:12px;color:#6b635a}}
.site #cv-downloads .cv-download-foot {{
    margin:26px 0 0;color:#6b635a;font-size:12px;line-height:1.65;
}}
.site #cv-downloads .cv-related-links {{
    display:flex;flex-wrap:wrap;gap:18px;margin-top:24px;
}}
.site #cv-downloads .cv-related-links a {{
    font-size:13px;font-weight:650;color:#71532e!important;text-decoration:underline;
    text-underline-offset:5px;
}}
@media(max-width:850px), (max-device-width:850px) {{
    .site #cv-downloads .cv-format-grid {{grid-template-columns:1fr}}
}}
</style>
<section id="cv-downloads" aria-labelledby="cv-download-title" data-analytics-section="cv-formats">
    <div class="cv-download-inner">
      <p class="cv-download-kicker">Three perspectives · One career</p>
      <h2 id="cv-download-title">Choose how to introduce my work.</h2>
      <p class="cv-download-intro">The same professional background, presented for three different conversations: understanding how I lead, reviewing my executive experience, or processing a formal application.</p>
      <div class="cv-format-grid">
        <article class="cv-format-card cv-format-card-featured">
          <div class="cv-format-label">Editorial profile · PDF</div>
          <h3>Leadership Perspective CV</h3>
          <p>My professional point of view, business contribution and signature work in one distinctive, visually led profile. This is the downloadable version of the page above.</p>
          <p class="cv-format-purpose"><b>Best for:</b> executive introductions, consulting conversations, advisory opportunities and professional partnerships.</p>
          <div class="cv-format-action">{leadership}</div>
        </article>
        <article class="cv-format-card">
          <div class="cv-format-label">Human review · PDF</div>
          <h3>Executive CV</h3>
          <p>A concise, structured view of my career, leadership responsibilities and relevant experience for people assessing a senior role.</p>
          <p class="cv-format-purpose"><b>Best for:</b> recruiters, hiring managers, executive search and direct job applications.</p>
          <div class="cv-format-action">{executive}</div>
        </article>
        <article class="cv-format-card">
          <div class="cv-format-label">Automated application · PDF</div>
          <h3>Recruitment-ready CV</h3>
          <p>A simplified, machine-readable document with clearly marked experience, qualifications, skills and language fields for recruitment software.</p>
          <p class="cv-format-purpose"><b>Best for:</b> Workday and other applicant-tracking systems that accept PDF.</p>
          <div class="cv-format-action">{recruitment}</div>
        </article>
      </div>
      <p class="cv-download-foot">When applying through a recruitment system, verify the extracted dates, job titles and qualifications before submitting. Machine-readable design reduces parsing problems; it does not eliminate them.</p>
      <div class="cv-related-links">
        <a href="?page=impact" target="_self" data-hq-event="cv_explore_leadership">Explore AI leadership</a>
        <a href="?page=about" target="_self" data-hq-event="cv_explore_about">About me</a>
        <a href="?page=contact" target="_self" data-hq-event="cv_contact">Get in touch</a>
      </div>
    </div>
</section>
"""

    return nav("cv") + "<main>" + editorial + downloads + "</main>" + footer()

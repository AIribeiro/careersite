from __future__ import annotations

import site_assets
from pathlib import Path
from html import escape
from site_assets import CV_URI, EMAIL, LINKEDIN, ADVISORY_EMAIL, READERS_EMAIL
from site_components import nav, CV_DOWNLOAD_NAME
from about_next_navigation import portfolio_next_navigation


# Repository-backed PDFs use the same Streamlit static route as the CV page.
_CONTACT_STATIC = Path(__file__).resolve().parents[1] / "static"
_CONTACT_CV_FORMATS = (
    (
        "leadership_perspective",
        "Jair_Ribeiro_CV_Leadership_Perspective.pdf",
        "Leadership proposition",
        "Leadership Perspective CV",
        "An editorial profile of my leadership philosophy, enterprise AI experience and selected business contributions, illustrated through signature case studies.",
        "Executive introductions, consulting and advisory discussions, partnerships and senior stakeholder conversations.",
        "Download Leadership Perspective CV",
    ),
    (
        "executive",
        CV_DOWNLOAD_NAME,
        "Executive assessment",
        "Executive CV",
        "A concise, structured account of career progression, leadership mandates, professional achievements and qualifications.",
        "Executive search, hiring managers, recruiters and direct assessment for senior leadership roles.",
        "Download Executive CV",
    ),
    (
        "ats",
        "Jair_Ribeiro_CV_ATS.pdf",
        "Formal recruitment",
        "Recruitment-ready CV",
        "A machine-readable presentation of employment history, qualifications, skills and languages, designed to reduce parsing issues in recruitment systems.",
        "Formal online applications, Workday and other applicant tracking systems that accept PDFs.",
        "Download Recruitment-ready CV",
    ),
)

_CONTACT_CV_CSS = """
<style>
.site #contact-cv {
  background:linear-gradient(135deg,#f7f3eb 0%,#eee7db 100%);
  border-top:1px solid #d6cbb9;border-bottom:1px solid #d6cbb9;
  padding:clamp(38px,5vw,66px) 0;scroll-margin-top:85px;
}
.site #contact-cv .contact-cv-heading {
  display:flex;justify-content:space-between;align-items:flex-end;
  flex-wrap:wrap;gap:15px 32px;margin-bottom:26px;
}
.site #contact-cv .contact-cv-heading h2 {
  font:500 clamp(31px,4.2vw,48px)/1.08 Georgia,serif;
  letter-spacing:-.025em;color:#14243a;margin:0 0 12px;
}
.site #contact-cv .contact-cv-heading p:not(.eyebrow) {
  font-size:15px;line-height:1.65;color:#526174;max-width:780px;margin:0;
}
.site #contact-cv .contact-cv-profile-link {
  display:inline-flex;align-items:center;gap:9px;font-weight:700;
  font-size:13px;color:#7a4229!important;text-decoration:underline!important;
  text-underline-offset:4px;padding:8px 0;min-height:44px;
}
.site #contact-cv .contact-cv-grid {
  display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;
}
.site #contact-cv .contact-cv-card {
  min-width:0;display:flex;flex-direction:column;padding:clamp(19px,2.4vw,27px);
  background:#fffdf8;border:1px solid #d8cfc0;border-radius:4px;
  box-shadow:0 4px 16px rgba(11,18,32,.045);
}
.site #contact-cv .contact-cv-card--featured {
  color:#fff;background:linear-gradient(145deg,#17283d,#0b1729);
  border-color:#32465b;border-top:3px solid #c18b55;
}
.site #contact-cv .contact-cv-kicker {
  display:block;font-size:10px;font-weight:800;letter-spacing:.13em;
  text-transform:uppercase;color:#92502d;margin:0 0 14px;
}
.site #contact-cv .contact-cv-card--featured .contact-cv-kicker {color:#ebbb8d}
.site #contact-cv .contact-cv-card h3 {
  font:500 clamp(22px,2.3vw,27px)/1.18 Georgia,serif;
  color:#14243a;margin:0 0 13px;
}
.site #contact-cv .contact-cv-card p {
  font-size:14px;line-height:1.62;color:#526174;margin:0 0 17px;
}
.site #contact-cv .contact-cv-card--featured h3 {color:#fffdf8}
.site #contact-cv .contact-cv-card--featured p {color:#d2dbe4}
.site #contact-cv .contact-cv-purpose {
  margin-top:auto!important;padding-top:14px;border-top:1px solid #ded5c7;
}
.site #contact-cv .contact-cv-card--featured .contact-cv-purpose {
  border-color:rgba(255,255,255,.19);
}
.site #contact-cv .contact-cv-purpose strong {
  display:block;font-size:11px;letter-spacing:.04em;
  text-transform:uppercase;color:#24374a;margin-bottom:5px;
}
.site #contact-cv .contact-cv-card--featured .contact-cv-purpose strong {color:#edbd91}
.site #contact-cv .contact-cv-download {
  display:flex;align-items:center;justify-content:space-between;gap:8px;
  width:100%;min-height:46px;padding:12px 14px;margin-top:3px;
  border:1px solid #a87b52;border-radius:3px;
  color:#633d26!important;background:transparent;
  font-size:12px;line-height:1.4;font-weight:750;text-decoration:none!important;
}
.site #contact-cv .contact-cv-card--featured .contact-cv-download {
  color:#142132!important;background:#e8bc91;border-color:#e8bc91;
}
.site #contact-cv .contact-cv-download:hover {background:#f0e5d7}
.site #contact-cv .contact-cv-card--featured .contact-cv-download:hover {background:#f3cea9}
.site #contact-cv .contact-cv-download:focus-visible,
.site #contact-cv .contact-cv-profile-link:focus-visible {outline:2px solid #a86e40;outline-offset:3px}
.site #contact-cv .contact-cv-file-note {
  font-size:12px;color:#586575;margin:18px 0 0;line-height:1.55;
}
@media(max-width:850px),(max-device-width:850px){
  .site #contact-cv .contact-cv-grid {grid-template-columns:1fr}
  .site #contact-cv .contact-cv-heading {align-items:flex-start}
}
</style>
"""


def contact_cv_section() -> str:
    cards = []
    for key, filename, audience, title, description, purpose, label in _CONTACT_CV_FORMATS:
        href = CV_URI if filename == CV_DOWNLOAD_NAME else f"app/static/{filename}"
        event = f"cv_download_{key}_contact"
        featured = " contact-cv-card--featured" if key == "leadership_perspective" else ""
        download = (
            f'<a class="btn contact-cv-download" href="{escape(href, quote=True)}" '
            f'download="{escape(filename, quote=True)}" data-hq-event="{event}">'
            f'{escape(label)} <span aria-hidden="true">↓</span></a>'
            if href and (_CONTACT_STATIC / filename).is_file()
            else '<p role="status">PDF temporarily unavailable.</p>'
        )
        cards.append(
            f'<article class="contact-cv-card{featured}">'
            f'<span class="contact-cv-kicker">{escape(audience)} · PDF</span>'
            f'<h3>{escape(title)}</h3><p>{escape(description)}</p>'
            '<p class="contact-cv-purpose"><strong>Best suited to</strong>'
            f'{escape(purpose)}</p>{download}</article>'
        )
    return (
        _CONTACT_CV_CSS
        + '<section id="contact-cv" aria-labelledby="contact-cv-title" '
        'data-analytics-section="contact-cv-formats"><div class="container">'
        '<div class="contact-cv-heading"><div>'
        '<p class="eyebrow">Professional profile · Three formats</p>'
        '<h2 id="contact-cv-title">Download my CV.</h2>'
        '<p>One professional record, three ways to assess it. Choose the format '
        'that best suits your purpose: understanding my leadership proposition, '
        'evaluating executive experience or processing a formal application.</p></div>'
        '<a class="btn contact-cv-profile-link" href="?page=cv" target="_self" '
        'data-hq-event="cv_choices_contact_leadership">Explore my full leadership profile →</a></div>'
        '<div class="contact-cv-grid">' + "".join(cards) + '</div>'
        '<p class="contact-cv-file-note">All three versions are available as direct PDF downloads. '
        'The recruitment-ready format supports automated parsing; check imported fields before submitting an application.</p>'
        '</div></section>'
    )


def contact() -> str:
    cv = f'<a href="?page=cv" target="_self" data-hq-event="cv_choices_contact">View CV formats →</a>' if CV_URI else ""
    contact_uri = getattr(site_assets, "CONTACT_URI", site_assets.ABOUT_BW_URI)
    # Contact-specific semantic footer: one final contact block instead of a
    # duplicate sidebar and stacked links. The three actions remain a row.
    contact_footer = f'''<footer class="footer contact-footer" aria-label="Direct contact">
      <div class="container">
        <div class="contact-footer-row">
          <div class="contact-footer-intro">
            <p class="contact-footer-eyebrow">Direct contact</p>
            <p>Email or LinkedIn is the easiest way to reach me.</p>
          </div>
          <nav class="contact-footer-links" aria-label="Contact options">
            <a href="mailto:{EMAIL}" aria-label="Email {EMAIL}" data-hq-event="email_contact">
              <span class="contact-footer-email-full">{EMAIL}</span>
              <span class="contact-footer-email-short">Email</span>
            </a>
            <a href="{LINKEDIN}" target="_blank" rel="noopener" data-hq-event="linkedin_contact">LinkedIn ↗</a>
            {cv}
          </nav>
        </div>
        <p class="contact-footer-copyright">© 2026 Jair Ribeiro · Gothenburg, Sweden · <a href="?page=privacy" target="_self" data-hq-event="contact_privacy">Privacy &amp; data</a> · <a href="?page=advisory" target="_self" data-hq-event="contact_advisory">Executive advisory</a></p>
      </div>
    </footer>'''
    return f'''{nav("contact")}<main><section class="pagehero"><div class="container"><p class="eyebrow">Contact</p><h1>Connect on AI &amp; Data leadership.</h1><p>My work connects AI and data strategy with business priorities, technical delivery, responsible adoption and practical results.</p><div class="actions"><a class="btn primary" href="mailto:{EMAIL}" data-hq-event="contact_hero_email">Contact me →</a><a class="btn ghost" href="#contact-cv" target="_self" data-hq-event="cv_choices_contact_hero">Download my CV ↓</a></div></div></section>{contact_cv_section()}<section class="section paper"><div class="container contactgrid contactgrid-wide"><div><p class="eyebrow">Where my experience fits</p><h2>Start with the problem, not a long list of titles.</h2><p>The work in this portfolio focuses on helping large organizations make better choices about AI and data, from deciding where to focus to making new capabilities useful in everyday work. It spans:</p><div class="focus"><div>Enterprise AI &amp; Data leadership</div><div>Enterprise AI adoption, coaching and workflow change</div><div>AI / Data operating models and Centers of Excellence</div><div>AI governance and Responsible AI</div><div>AI portfolio, value and cross-functional product delivery</div><div>Selected advisory or interim leadership work</div></div><p>Based in Gothenburg · Leadership opportunities across Sweden, including Stockholm · Hybrid, remote and travel arrangements considered.</p></div></div></section><section class="section white" id="contact-pathways" aria-labelledby="contact-pathways-title" data-analytics-section="contact-pathways">
 <div class="container"><p class="eyebrow">The right conversation</p><div class="head"><h2 id="contact-pathways-title">Choose a direct route.</h2><p>A short explanation of the context is useful. These addresses serve different purposes and reach the appropriate conversation.</p></div>
 <div class="grid3 contact-pathways-grid">
  <article class="card"><span class="org">Leadership &amp; speaking</span><h3>Direct contact</h3><p>Career mandates, leadership conversations, panels and professional invitations.</p><p><a href="mailto:{EMAIL}" data-hq-event="contact_personal_route">{EMAIL} →</a></p></article>
  <article class="card"><span class="org">Selective pro-bono advisory</span><h3>Business decisions</h3><p>Submit a specific AI or data leadership decision for individual review. Focused discussions are free, subject to relevance and availability.</p><p><a href="?page=advisory" target="_self" data-hq-event="contact_advisory_route">Explore executive advisory →</a></p></article>
  <article class="card"><span class="org">Free Executive AI Reader Library</span><h3>Reader assistance</h3><p>Help with free registration, complete publications and available infographic PDFs.</p><p><a href="mailto:{READERS_EMAIL}" data-hq-event="contact_reader_route">{READERS_EMAIL} →</a></p></article>
 </div></div></section><section class="section contact-closing" aria-labelledby="contact-closing-title"><div class="container contactvisual"><div class="contact-closing-copy"><p class="eyebrow contact-closing-eyebrow">A first conversation</p><h2 id="contact-closing-title">Where can AI and data make a real impact?</h2><p>The best conversations start with a business challenge: what needs to improve, what is slowing progress, and what results matter most. From there, we can focus on the priorities, people and decisions that make a difference.</p><span class="contact-closing-rule" aria-hidden="true"></span></div><div class="contact-closing-visual"><figure class="contactportrait"><img src="{contact_uri}" alt="Jair Ribeiro speaking at an industry leadership panel" loading="lazy" decoding="async"></figure></div></div></section>{portfolio_next_navigation("contact")}</main>{contact_footer}'''

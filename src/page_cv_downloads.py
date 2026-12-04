from __future__ import annotations

"""One editorial profile, CV download and contact experience.

The imported HTML is the visual master. Its source and PDF are unchanged.
Website-only sections are inserted into the existing editorial wrapper.
Both historical public routes use this renderer, with no second landing page.
"""
from pathlib import Path
from html import escape
import site_assets
from site_assets import CV_URI, EMAIL, LINKEDIN, READERS_EMAIL
from site_components import nav, footer, CV_DOWNLOAD_NAME

STATIC = Path(__file__).resolve().parents[1] / "static"
EDITORIAL_FRAGMENT = STATIC / "Jair_Ribeiro_CV_Leadership_Perspective_Fragment.html"
LEADERSHIP_PDF = "Jair_Ribeiro_CV_Leadership_Perspective.pdf"

_FORMATS = (
    ("leadership_perspective", LEADERSHIP_PDF, "Leadership proposition",
     "Leadership Perspective CV",
     "An editorial account of my leadership philosophy, enterprise AI experience and signature work. The downloadable counterpart of this profile.",
     "Executive introductions, consulting, advisory and senior stakeholder conversations."),
    ("executive", CV_DOWNLOAD_NAME, "Executive assessment", "Executive CV",
     "A concise, structured record of career progression, leadership mandates, professional achievements and qualifications.",
     "Executive search, hiring managers and direct assessment for senior leadership roles."),
    ("ats", "Jair_Ribeiro_CV_ATS.pdf", "Formal recruitment", "Recruitment-ready CV",
     "A machine-readable record of employment, qualifications, skills and languages, designed to reduce parsing issues in recruitment software.",
     "Online applications, Workday and other applicant tracking systems that accept PDFs."),
)

# Use the imported profile's variables, typography, spacing and card geometry.
_EDITORIAL_CONTACT_CSS = """
<style>
.site #cv-editorial .profile-quick-actions{display:flex;flex-wrap:wrap;gap:12px;margin-top:24px;position:relative;z-index:2}
.site #cv-editorial .profile-action{display:inline-flex;align-items:center;justify-content:center;gap:12px;min-height:44px;padding:12px 17px;border-radius:3px;border:1px solid var(--gold-soft);font:600 13px/1.35 Inter,Arial,sans-serif;letter-spacing:0;text-decoration:none!important;color:var(--gold-soft)!important;white-space:normal;text-align:center}
.site #cv-editorial .profile-action-primary{background:var(--gold-soft);color:var(--ink)!important}
.site #cv-editorial .profile-action-primary:hover{background:#dab072}
.site #cv-editorial .profile-action:not(.profile-action-primary):hover{background:rgba(198,154,85,.12)}
.site #cv-editorial .profile-action:focus-visible,.site #cv-editorial .profile-contact-link:focus-visible{outline:2px solid var(--gold-soft);outline-offset:4px}
.site #cv-editorial #cv-downloads{scroll-margin-top:80px;background:var(--paper-2);border-bottom:1px solid var(--line);padding:clamp(34px,4.8vw,60px) 0}
.site #cv-editorial .profile-download-heading{display:flex;align-items:flex-end;justify-content:space-between;gap:20px;flex-wrap:wrap;margin-bottom:24px}
.site #cv-editorial .profile-download-heading .eyebrow{margin-bottom:10px}
.site #cv-editorial .profile-download-heading p{color:var(--stone);font-size:15px;max-width:730px;margin-top:12px;line-height:1.6}
.site #cv-editorial .profile-download-grid,.site #cv-editorial .profile-route-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(12px,1.6vw,20px)}
.site #cv-editorial .profile-format{display:flex;flex-direction:column;min-width:0;background:var(--paper);border:1px solid var(--line);border-radius:4px;padding:clamp(18px,2.1vw,25px)}
.site #cv-editorial .profile-format-featured{background:var(--graphite);border-color:#51463a;border-top:3px solid var(--gold-soft);color:var(--paper)}
.site #cv-editorial .profile-format .eyebrow{font-size:10px;letter-spacing:.13em;margin-bottom:12px}
.site #cv-editorial .profile-format-featured .eyebrow{color:var(--gold-soft)}
.site #cv-editorial .profile-format h3,.site #cv-editorial .profile-route h3{font:400 clamp(21px,2.1vw,26px)/1.16 Fraunces,Georgia,serif;letter-spacing:-.02em;color:var(--ink);margin-bottom:12px}
.site #cv-editorial .profile-format-featured h3{color:var(--paper)}
.site #cv-editorial .profile-format p{font-size:14px;line-height:1.6;color:var(--stone);margin-bottom:16px}
.site #cv-editorial .profile-format-featured p{color:#d8d0c4}
.site #cv-editorial .profile-format .profile-purpose{margin-top:auto;padding-top:12px;border-top:1px solid var(--line)}
.site #cv-editorial .profile-format-featured .profile-purpose{border-color:rgba(255,255,255,.18)}
.site #cv-editorial .profile-purpose strong{display:block;color:var(--graphite);font:600 10px/1.5 'IBM Plex Mono',monospace;text-transform:uppercase;letter-spacing:.1em;margin-bottom:5px}
.site #cv-editorial .profile-format-featured .profile-purpose strong{color:var(--gold-soft)}
.site #cv-editorial .profile-format .profile-action{width:100%;margin-top:4px;justify-content:space-between;color:#624a2c!important;border-color:var(--gold)}
.site #cv-editorial .profile-format-featured .profile-action{color:var(--ink)!important;border-color:var(--gold-soft)}
.site #cv-editorial .profile-file-note{margin-top:17px;font-size:12px;color:var(--stone);line-height:1.55}
.site #cv-editorial .profile-fit{padding:clamp(38px,5vw,62px) 0;border-top:1px solid var(--line)}
.site #cv-editorial .profile-fit-grid{display:grid;grid-template-columns:1.35fr .65fr;gap:clamp(24px,4vw,48px);align-items:center}
.site #cv-editorial .profile-fit .eyebrow{margin-bottom:12px}
.site #cv-editorial .profile-fit .sec-title{margin-bottom:16px}
.site #cv-editorial .profile-fit p{font-size:15px;color:var(--stone);line-height:1.7;margin-bottom:16px}
.site #cv-editorial .profile-fit .tags{margin-bottom:17px}
.site #cv-editorial .profile-fit-photo{margin:0;border:1px solid var(--line);padding:6px;background:var(--paper-2)}
.site #cv-editorial .profile-fit-photo img{display:block;width:100%;height:auto;max-height:300px;object-fit:cover}
.site #cv-editorial #contact-pathways{scroll-margin-top:80px}
.site #cv-editorial .profile-close-intro{max-width:760px;margin:0 auto 28px;color:#cfc6ba;font-size:15px;line-height:1.7}
.site #cv-editorial .profile-route-grid{text-align:left;margin:28px 0}
.site #cv-editorial .profile-route{display:flex;flex-direction:column;min-width:0;border:1px solid #51463a;background:#26221e;border-radius:4px;padding:clamp(18px,2.2vw,26px)}
.site #cv-editorial .profile-route .eyebrow{color:var(--gold-soft);font-size:10px;letter-spacing:.12em;margin-bottom:12px}
.site #cv-editorial .profile-route h3{color:var(--paper)}
.site #cv-editorial .profile-route p{font-size:14px;color:#cfc6ba;line-height:1.6;margin-bottom:18px}
.site #cv-editorial .profile-contact-link{display:block;overflow-wrap:anywhere;margin-top:auto;padding-top:12px;border-top:1px solid #51463a;color:var(--gold-soft)!important;text-decoration:none;font-size:13px;font-weight:600;line-height:1.5}
.site #cv-editorial .profile-contact-link:hover{text-decoration:underline}
.site #cv-editorial .profile-contact-extra,.site #cv-editorial .profile-explore{display:flex;flex-wrap:wrap;justify-content:center;gap:12px 25px;margin-top:20px}
.site #cv-editorial .profile-contact-extra a,.site #cv-editorial .profile-explore a{font-size:13px;color:var(--gold-soft)!important;text-decoration:underline;text-underline-offset:4px}
.site #cv-editorial .profile-contact-extra span{font-size:13px;color:#bdb4a8}
.site #cv-editorial .profile-explore{border-top:1px solid #51463a;padding-top:20px;margin-top:32px}
@media(max-width:850px),(max-device-width:850px){
  .site #cv-editorial .profile-download-grid,.site #cv-editorial .profile-route-grid{grid-template-columns:1fr}
  .site #cv-editorial .profile-fit-grid{grid-template-columns:1fr}
  .site #cv-editorial .profile-fit-photo{max-width:480px}
}
@media(max-width:520px),(max-device-width:520px){
  .site #cv-editorial .profile-quick-actions{gap:9px}
  .site #cv-editorial .profile-quick-actions .profile-action{flex:1 1 130px}
  .site #cv-editorial .profile-fit .tag{white-space:normal}
}
</style>
"""


def _download_section() -> str:
    cards = []
    for key, filename, audience, title, description, purpose in _FORMATS:
        featured = key == "leadership_perspective"
        href = CV_URI if filename == CV_DOWNLOAD_NAME else f"app/static/{filename}"
        event = f"cv_download_{key}_contact"
        action = "profile-action profile-action-primary" if featured else "profile-action"
        download = (
            f'<a class="{action}" href="{escape(href, quote=True)}" '
            f'download="{escape(filename, quote=True)}" data-hq-event="{event}" '
            f'aria-label="Download {escape(title, quote=True)} (PDF)">'
            'Download PDF <span aria-hidden="true">↓</span></a>'
            if href and (STATIC / filename).is_file()
            else '<p role="status">PDF temporarily unavailable.</p>'
        )
        cards.append(
            f'<article class="profile-format{" profile-format-featured" if featured else ""}">'
            f'<div class="eyebrow">{escape(audience)} · PDF</div>'
            f'<h3>{escape(title)}</h3><p>{escape(description)}</p>'
            f'<p class="profile-purpose"><strong>Best suited to</strong>{escape(purpose)}</p>'
            f'{download}</article>'
        )
    return (
        '<section id="cv-downloads" aria-labelledby="cv-download-title" data-analytics-section="cv-formats">'
        '<div id="contact-cv" class="wrap"><div class="profile-download-heading"><div>'
        '<div class="eyebrow">Professional profile · Three formats</div>'
        '<h2 id="cv-download-title" class="sec-title">Download my <em>CV.</em></h2>'
        '<p>One professional record, three ways to assess it. Choose the version that suits the decision at hand.</p>'
        '</div></div><div class="profile-download-grid">' + "".join(cards) + '</div>'
        '<p class="profile-file-note">All formats are direct PDF downloads. '
        'For automated applications, review the imported fields before submitting.</p></div></section>'
    )


def _career_fit() -> str:
    photo = getattr(site_assets, "CONTACT_URI", "") or getattr(site_assets, "ABOUT_BW_URI", "")
    picture = (
        f'<figure class="profile-fit-photo"><img src="{escape(photo, quote=True)}" '
        'alt="Jair Ribeiro contributing to an industry leadership panel" loading="lazy" decoding="async"></figure>'
        if photo else ""
    )
    return (
        '<section class="profile-fit" id="career-fit" aria-labelledby="career-fit-title" '
        'data-analytics-section="contact-career-fit"><div class="wrap profile-fit-grid"><div>'
        '<div class="eyebrow">Where my experience fits</div>'
        '<h2 id="career-fit-title" class="sec-title">Start with the <em>business problem.</em></h2>'
        '<p>The best conversations begin with what needs to improve, what is slowing progress and what results matter. '
        'My work connects AI and data strategy with technical delivery, adoption and accountable business ownership.</p>'
        '<div class="tags">'
        '<span class="tag">Enterprise AI &amp; Data leadership</span>'
        '<span class="tag">AI adoption, coaching &amp; workflow change</span>'
        '<span class="tag">Operating models &amp; Centers of Excellence</span>'
        '<span class="tag">AI governance &amp; Responsible AI</span>'
        '<span class="tag">Portfolio, value &amp; cross-functional delivery</span>'
        '<span class="tag">Selected advisory &amp; interim leadership</span>'
        '</div><p>Based in Gothenburg · Leadership opportunities across Sweden, including Stockholm · '
        'Hybrid, remote and travel arrangements considered.</p></div>' + picture + '</div></section>'
    )


def _contact_close() -> str:
    email = escape(EMAIL, quote=True)
    linkedin = escape(LINKEDIN, quote=True)
    readers = escape(READERS_EMAIL, quote=True)
    return (
        '<section class="close" id="contact-pathways" aria-labelledby="contact-title" '
        'data-analytics-section="contact-pathways"><div class="wrap">'
        '<div class="eyebrow">Let’s create value</div>'
        '<h2 id="contact-title">AI doesn’t create value in the lab. It creates value when '
        '<b>the business owns it</b>. Let’s build that.</h2>'
        '<p class="profile-close-intro">Whether you are considering a leadership mandate, '
        'working through an AI investment decision or inviting me to contribute to a professional conversation, '
        'choose the most direct route below.</p>'
        '<div class="profile-route-grid">'
        '<article class="profile-route"><div class="eyebrow">Leadership &amp; speaking</div>'
        '<h3>Direct contact</h3><p>Career mandates, executive conversations, panels and professional invitations.</p>'
        f'<a class="profile-contact-link" href="mailto:{email}" data-hq-event="contact_personal_route">{email} →</a></article>'
        '<article class="profile-route"><div class="eyebrow">Selective pro-bono advisory</div>'
        '<h3>Business decisions</h3><p>Submit a specific AI or data leadership decision for individual review. '
        'Focused discussions are free, subject to relevance and availability.</p>'
        '<a class="profile-contact-link" href="?page=advisory" target="_self" data-hq-event="contact_advisory_route">Explore Executive Advisory →</a></article>'
        '<article class="profile-route"><div class="eyebrow">Free Executive AI Reader Library</div>'
        '<h3>Reader assistance</h3><p>Help with free registration, complete publications and available infographic PDFs.</p>'
        f'<a class="profile-contact-link" href="mailto:{readers}" data-hq-event="contact_reader_route">{readers} →</a></article>'
        '</div><div class="profile-contact-extra">'
        f'<a href="{linkedin}" target="_blank" rel="noopener" data-hq-event="linkedin_contact">Connect on LinkedIn ↗</a>'
        '<a href="tel:+46767612158" data-hq-event="contact_phone">+46 76 761 21 58</a>'
        '<span>Gothenburg, Sweden</span></div>'
        '<nav class="profile-explore" aria-label="Continue exploring the portfolio">'
        '<a href="?page=impact" target="_self" data-hq-event="contact_next_impact">AI Leadership →</a>'
        '<a href="?page=ai-data-governance" target="_self" data-hq-event="contact_next_ai_data_governance">AI &amp; Data Governance →</a>'
        '<a href="?page=thinking" target="_self" data-hq-event="contact_next_thinking">Thinking →</a>'
        '<a href="?page=about" target="_self" data-hq-event="contact_next_about">About →</a>'
        '</nav></div></section>'
    )


def cv_downloads() -> str:
    """Render the canonical Contact & CV page for both public entry URLs."""
    editorial = EDITORIAL_FRAGMENT.read_text(encoding="utf-8")
    quick = (
        '<div class="profile-quick-actions" data-analytics-section="profile-quick-actions">'
        '<a class="profile-action profile-action-primary" href="#cv-downloads" target="_self" '
        'data-hq-event="cv_choices_profile_shortcut">Download my CV ↓</a>'
        '<a class="profile-action" href="#contact-pathways" target="_self" '
        'data-hq-event="contact_profile_shortcut">Get in touch ↓</a></div>'
    )
    # Website-specific insertions, not edits to the approved standalone artifact.
    hero_marker = '    </div>\n    <div class="portrait-frame">'
    if editorial.count(hero_marker) != 1 or editorial.count("<!-- THESIS -->") != 1 or editorial.count("<!-- CLOSE -->") != 1:
        raise ValueError("Editorial master structure changed; review integration anchors.")
    editorial = editorial.replace(hero_marker, quick + "\n" + hero_marker, 1)
    # On the website itself, direct email is more useful than a self-link.
    editorial = editorial.replace(
        '<a href="https://jairribeiro.com/?source=cv">jairribeiro.com</a>',
        f'<a href="mailto:{escape(EMAIL, quote=True)}" data-hq-event="email_contact_hero">{escape(EMAIL)}</a>',
        1,
    )
    editorial = editorial.replace("<!-- THESIS -->", _download_section() + "\n<!-- THESIS -->", 1)
    editorial = editorial.split("<!-- CLOSE -->", 1)[0] + _career_fit() + _contact_close() + "</div>"
    # The shared footer's CV link stays in this document instead of reopening it.
    contact_footer = footer().replace('href="?page=cv"', 'href="#cv-downloads"', 1)
    return nav("contact") + _EDITORIAL_CONTACT_CSS + '<main data-unified-profile="contact-cv">' + editorial + "</main>" + contact_footer

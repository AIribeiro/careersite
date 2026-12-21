"""Unlisted introduction for potential employers and professional connections."""
from __future__ import annotations

from html import escape

from career_facts import PUBLIC_LOCATION, VOLVO_AI_INITIATIVES, VOLVO_AI_LEARNING_SESSIONS
from site_assets import CV_URI, EMAIL, HERO_URI, LINKEDIN
from site_components import CV_DOWNLOAD_NAME, footer, nav
from site_journey import URL
from site_media import HOME_STUDIO_URI

_CAPABILITIES = (
    ("Enterprise AI strategy",
     "I work with business leaders to choose which problems to tackle, compare AI opportunities and build a portfolio with clear priorities."),
    ("AI delivery and adoption",
     "I bring business teams and engineers together to test solutions against real work and help people develop the skills to use them."),
    ("Data and analytics leadership",
     "I lead analytics initiatives from the business question through delivery, balancing new priorities with the needs of teams who rely on the service every day."),
    ("AI governance and operating models",
     "I help leaders define who makes decisions, how risks are assessed and who takes responsibility for AI once it is in use."),
)

_SCOPE = (
    ("80+", "AI opportunities brought into one portfolio at MSX"),
    (VOLVO_AI_INITIATIVES, "AI initiatives, prototypes and projects I helped shape"),
    ("4,000+", "Users served by the Power BI Premium capacity I owned"),
    (VOLVO_AI_LEARNING_SESSIONS, "Practical AI learning sessions I delivered"),
)

_CASES = (
    ("ai-portfolio-decisions", "MSX International", "Turning AI ideas into business priorities",
     "I introduced common criteria for comparing AI proposals. Business leaders could weigh expected value against data readiness, delivery risks and the resources each team could commit.",
     "How I prioritised proposals"),
    ("operational-governance", "Volvo Trucks", "Bringing analytics into everyday operations",
     "I led analytics initiatives using Databricks and Power BI Premium across warranty, sales and aftermarket. I also owned the Premium capacity serving more than 4,000 users.",
     "How I led the work"),
    ("customer-interview-analyzer", "Product development", "Using AI to learn from customer interviews",
     "I led development of an AI prototype that translated and summarised customer interviews. We tested its accuracy across languages and assessed what a wider rollout would take.",
     "What we tested"),
)

_STYLE = """
<style>
.site .welcome-page{--welcome-ink:#101b2c;--welcome-accent:#913b14;color:var(--welcome-ink)}
.site .welcome-intro{background:#000;color:white}
.site .welcome-intro .jr-wrap{display:grid;grid-template-columns:55fr 45fr;align-items:center}
.site .welcome-copy{padding:clamp(34px,3.8vw,60px) 0}
.site .welcome-intro .eyebrow{color:#ffc18d;font-size:12px;margin:0 0 14px}
.site .welcome-intro h1{color:white;font:500 clamp(54px,6.3vw,96px)/1.04 Georgia,serif;letter-spacing:-.045em;margin:0;padding:0}
.site .welcome-intro h1 span{display:block;color:#ffcea5;letter-spacing:-.025em;font-size:clamp(24px,2.5vw,36px);line-height:1.2;margin:8px 0 22px}
.site .welcome-copy p:not(.eyebrow){color:#e3e7ed;font-size:clamp(17px,1.35vw,20px);line-height:1.48;margin:12px 0;max-width:31em}
.site .welcome-copy .availability{display:block;color:#ffcea5;font-size:15px;line-height:1.5;margin:16px 0}
.site .welcome-page .actions{margin-top:22px;gap:12px;flex-wrap:wrap}
.site .welcome-page .actions .btn{font-size:16px;min-height:48px;padding:13px 20px;line-height:1.35}
.site .welcome-page .primary{background:#ad491a;color:#fff}
.site .welcome-page .primary:hover{background:var(--welcome-accent)}
.site .welcome-page .btn.ghost{color:#fff!important;border-color:#aab4c3}
.site .welcome-page .ghost:hover{background:#25354c}
.site .welcome-intro .welcome-cv-link .btn{display:inline-flex;align-items:center;color:#ffcea5!important;background:transparent;border:0;text-decoration:underline;text-underline-offset:4px;padding:8px 0;min-height:44px;font-size:15px}
.site .welcome-page a:focus-visible{outline:3px solid #cf773c;outline-offset:3px}
.site .welcome-photo{align-self:stretch;position:relative;min-width:0}
.site .welcome-photo img{width:100%;height:100%;position:absolute;inset:0;object-fit:cover;object-position:50% 15%;mask-image:linear-gradient(to right,transparent,#000 17%)}
.site .welcome-band{padding:clamp(32px,3.6vw,58px) 0}
.site .welcome-band h2{color:inherit;font:500 clamp(32px,3.4vw,50px)/1.12 Georgia,serif;letter-spacing:-.035em;margin:0 0 28px;padding:0;text-wrap:balance}
.site .welcome-columns{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(16px,2.6vw,36px)}
.site .welcome-capabilities-grid{grid-template-columns:repeat(4,minmax(0,1fr))}
.site .welcome-item{display:flex;flex-direction:column;border-top:2px solid #b86134;padding:18px 0 0}
.site .welcome-item .eyebrow{font-size:11px;color:#8f441e;margin:0 0 9px}
.site .welcome-band h3{margin:0;color:var(--welcome-ink);font:500 clamp(23px,2vw,29px)/1.18 Georgia,serif;letter-spacing:-.02em;text-wrap:balance}
.site .welcome-band p:not(.eyebrow){font-size:17px;line-height:1.55;margin:12px 0 0;color:#354355}
.site .welcome-examples{background:#fffdf9}
.site .welcome-examples .welcome-item{border:0;padding:0}
.site .welcome-band a.welcome-link{display:flex;align-items:center;justify-content:flex-start;align-self:flex-start;text-align:left;background:none;border:0;padding:10px 0 0;min-height:48px;margin-top:auto;font-size:16px;line-height:1.45;color:var(--welcome-accent)!important;font-weight:650;text-decoration:underline;text-underline-offset:4px;white-space:normal}
.site .welcome-band a.welcome-link:hover{color:#58250c!important}
.site .welcome-scope{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));background:#101b2c;padding:24px 0;margin:0 0 36px}
.site .welcome-scope>div{display:flex;flex-direction:column-reverse;justify-content:flex-end;gap:7px;padding:0 clamp(16px,2vw,30px)}
.site .welcome-scope>div+div{border-left:1px solid #4a5461}
.site .welcome-scope dt{color:#f3f5fa;font-size:16px;line-height:1.45;font-weight:400}
.site .welcome-scope dd{margin:0;color:#ffcca3;font:500 clamp(36px,3.7vw,52px)/1.06 Georgia,serif;letter-spacing:-.03em}
.site .welcome-quotes{display:grid;grid-template-columns:1fr 1fr;gap:clamp(20px,4vw,64px);margin-bottom:20px}
.site .welcome-quotes figure{margin:0;padding:0 0 0 22px;border-left:2px solid #b86134;display:flex;flex-direction:column}
.site .welcome-quotes blockquote{margin:0 0 18px;padding:0;border:0;background:transparent;color:#17283d;font:400 clamp(22px,1.85vw,27px)/1.36 Georgia,serif}
.site .welcome-quotes figcaption{font-size:15px;color:#445367;line-height:1.5;margin-top:auto}
.site .welcome-quotes strong{display:block;font-size:17px;color:#101b2c}
.site .welcome-connect{background:var(--welcome-ink);color:white}
.site .welcome-connect .jr-wrap{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(270px,.7fr);gap:7%;align-items:center}
.site .welcome-connect h2{margin-bottom:15px}
.site .welcome-connect p:not(.eyebrow){color:#e3e7ed;max-width:63ch}
.site .welcome-connect .actions{display:grid;grid-template-columns:1fr;margin:0}
.site .welcome-connect .actions .btn{width:100%}
.site .welcome-connect .signature{color:#ffcca3;font:500 27px/1.1 Georgia,serif;display:block;margin-top:12px}
@media(max-width:1000px){
 .site .welcome-intro .jr-wrap{grid-template-columns:59fr 41fr}
 .site .welcome-photo img{object-fit:contain;object-position:center}
 .site .welcome-capabilities-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
 .site .welcome-scope{grid-template-columns:1fr 1fr;row-gap:24px}
 .site .welcome-scope>div:nth-child(3){border-left:0}
 .site .welcome-connect .jr-wrap{gap:26px}
}
@media(max-width:820px){
 .site .welcome-columns,.site .welcome-quotes,.site .welcome-connect .jr-wrap{grid-template-columns:1fr;gap:24px}
 .site .welcome-item{padding-top:14px}
 .site .welcome-examples .welcome-item+.welcome-item{border-top:1px solid #d5c9b9;padding-top:22px}
 .site .welcome-band p:not(.eyebrow){margin-top:8px;font-size:16px}
}
@media(max-width:700px){
 .site .welcome-intro .jr-wrap{grid-template-columns:1fr}
 .site .welcome-photo{grid-row:1;width:min(100%,360px);height:clamp(148px,47vw,206px);justify-self:center}
 .site .welcome-photo img{object-fit:cover;object-position:50% 14%;mask-image:linear-gradient(#000 76%,transparent)}
 .site .welcome-copy{padding:8px 0 26px}
 .site .welcome-intro .eyebrow{margin-bottom:8px;font-size:11px}
 .site .welcome-intro h1{font-size:clamp(40px,11vw,55px)}
 .site .welcome-intro h1 span{font-size:clamp(20px,5.6vw,26px);margin-bottom:14px}
 .site .welcome-copy p:not(.eyebrow){font-size:16px;margin:10px 0}
 .site .welcome-copy .availability{font-size:14px;margin:12px 0;text-wrap:balance}
 .site .welcome-intro .actions{display:grid;grid-template-columns:1fr auto;margin-top:16px;gap:8px}
 .site .welcome-page .actions .btn{font-size:15px;padding:12px 10px}
 .site .welcome-scope{margin:0 -6px 26px;padding:18px 0}
 .site .welcome-scope>div{padding:0 13px}
 .site .welcome-scope dt{font-size:14px}
 .site .welcome-quotes figure{padding-left:16px}
}
@media(max-width:375px){
 .site .welcome-intro .actions{grid-template-columns:1fr}
}
</style>
"""


def _download(placement: str, style: str) -> str:
    return (
        f'<a class="btn {style}" href="{escape(CV_URI)}" download="{escape(CV_DOWNLOAD_NAME)}" '
        f'data-hq-event="cv_download_executive_welcome_{placement}" '
        'aria-label="Download Executive CV (PDF)">Download Executive CV ↓</a>'
    )


def welcome() -> str:
    capabilities = "".join(
        f'<div class="welcome-item"><h3>{escape(title)}</h3><p>{escape(text)}</p></div>'
        for title, text in _CAPABILITIES
    )
    scope = "".join(
        f'<div><dt>{escape(label)}</dt><dd>{escape(value)}</dd></div>'
        for value, label in _SCOPE
    )
    cases = "".join(
        f'<article class="welcome-item"><p class="eyebrow">{escape(category)}</p>'
        f'<h3>{escape(title)}</h3><p>{escape(body)}</p>'
        f'<a class="btn text welcome-link" target="_self" href="{escape(URL[key])}" '
        f'data-hq-event="welcome_case_{key.replace("-", "_")}">{escape(action)} →</a></article>'
        for key, category, title, body, action in _CASES
    )
    return f'''{nav("welcome")}{_STYLE}<main class="welcome-page">
<section class="welcome-intro" data-analytics-section="welcome-introduction"><div class="jr-wrap">
<div class="welcome-copy">
<p class="eyebrow">{escape(PUBLIC_LOCATION)}</p>
<h1>Hi, I’m Jair.<span>Enterprise AI &amp; Data Leader</span></h1>
<p>I’m glad we connected. I help organisations put AI and data to work in everyday operations, whether that means spotting problems sooner, making sense of customer feedback or helping teams make better decisions.</p>
<p>After roles at IBM, Kimberly-Clark and Volvo Trucks, I led the AI &amp; Data Center of Excellence at MSX International.</p>
<p>I work with business and technical teams to test ideas in real workflows, prepare people to use them and establish who will own the work as it grows.</p>
<span class="availability">Available for leadership and advisory engagements · No sponsorship required</span>
<div class="actions">
<a class="btn primary" href="{escape(URL["cases"])}" target="_self" data-hq-event="welcome_explore_work">Explore my work →</a>
<a class="btn ghost" href="mailto:{escape(EMAIL)}" data-hq-event="email_welcome_intro">Get in touch →</a>
</div>
<div class="welcome-cv-link">{_download("intro", "text")}</div></div>
<div class="welcome-photo"><img src="{escape(HOME_STUDIO_URI or HERO_URI)}" alt="Jair Ribeiro" width="1440" height="1440" loading="eager" fetchpriority="high"></div>
</div></section>
<section class="welcome-band paper" data-analytics-section="welcome-capabilities"><div class="jr-wrap">
<h2>Where I make a difference</h2>
<div class="welcome-columns welcome-capabilities-grid">{capabilities}</div>
</div></section>
<section class="welcome-band welcome-examples" data-analytics-section="welcome-examples"><div class="jr-wrap">
<h2>A few examples of what I’ve led</h2>
<dl class="welcome-scope">{scope}</dl>
<div class="welcome-columns">{cases}</div>
</div></section>
<section class="welcome-band paper" data-analytics-section="welcome-recommendations"><div class="jr-wrap">
<h2>What people I’ve worked with say</h2>
<div class="welcome-quotes">
<figure><blockquote>“He listened, built trust and turned possible resistance into engagement.”</blockquote>
<figcaption><strong>Marco Autorino</strong>Former Chief People Officer, MSX International</figcaption></figure>
<figure><blockquote>“Beyond his technical skills, Jair is an inspiring leader who fosters teamwork, encourages curiosity, and empowers those around him to grow.”</blockquote>
<figcaption><strong>Claes Sandros</strong>My former direct manager at Volvo Trucks</figcaption></figure>
</div>
<a class="btn text welcome-link" href="{escape(URL["recommendations"])}" target="_self" data-hq-event="welcome_recommendations">Read the full recommendations →</a>
</div></section>
<section class="welcome-band welcome-connect" data-analytics-section="welcome-connect"><div class="jr-wrap">
<div><h2>What are you working on?</h2>
<p>Perhaps you’re exploring what AI could do for a particular part of the business, moving beyond initial tests or helping your teams make it part of their everyday work. I’d be glad to hear what you’re working on and exchange perspectives.</p>
<p>Thanks for taking the time to get to know me a little better.<span class="signature">Jair</span></p></div>
<div class="actions">
<a class="btn primary" href="mailto:{escape(EMAIL)}" data-hq-event="email_welcome">Let’s have a conversation →</a>
<a class="btn ghost" href="{escape(LINKEDIN)}" target="_blank" rel="noopener" data-hq-event="linkedin_welcome">Connect on LinkedIn ↗</a>
{_download("closing", "ghost")}
</div></div></section>
</main>{footer()}'''

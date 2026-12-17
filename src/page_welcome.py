"""Unlisted introduction for new professional connections."""
from __future__ import annotations

from html import escape

from career_facts import PUBLIC_LOCATION
from site_assets import HERO_URI, EMAIL, LINKEDIN
from site_components import nav, footer
from site_journey import URL
from site_media import HOME_STUDIO_URI
from welcome_card_style import WELCOME_CARD_CSS, card_header

_CASES = (
    ("ai-portfolio-decisions", "AI investment", "Which ideas deserve funding?",
     "At MSX, I brought 80+ AI opportunities into one portfolio so leaders could compare their value, risks and readiness before committing resources.",
     "How I prioritised the work"),
    ("customer-interview-analyzer", "Product development", "What did customers actually say?",
     "I led the work on a prototype that translated and summarised customer interviews. We tested how well it captured feedback across languages.",
     "What we tested"),
    ("operational-governance", "Data operations", "Who keeps the service running?",
     "At Volvo Trucks, I was responsible for shared analytics capacity serving over 4,000 people. Each new request meant weighing demand against capacity and support.",
     "How I managed capacity"),
)

_GUIDE = (
    ("AI Leadership", "Leadership cases", "The decisions I made with business and engineering teams, what we delivered and what remained open.", "impact", "See my work"),
    ("Governance", "Who owns what?", "How I split responsibility for AI between central teams and the people running each business area.", "ai-data-governance", "Explore governance"),
    ("Thinking", "Articles and Weekly AI", "My take on the choices behind enterprise AI, including how companies capture value from it.", "thinking", "Browse my writing"),
    ("Executive briefings", "AI decisions explained", "Short guides to investment, governance and the questions to ask before a wider rollout.", "briefings", "Read the briefings"),
    ("Advisory", "A second perspective", "Ways to work through a specific investment or rollout decision with me.", "advisory", "Explore advisory work"),
    ("About me", "From Italy to Sweden", "How my work in enterprise technology took me to Poland, IBM Watson and eventually Gothenburg.", "about", "Read my story"),
)

_STYLE = """
<style>
.site .welcome-intro{background:#000;color:white}
.site .welcome-intro .jr-wrap{display:grid;grid-template-columns:55fr 45fr;align-items:center}
.site .welcome-copy{padding:clamp(36px,4vw,70px) 0}
.site .welcome-intro .eyebrow{color:#ffc18d;font-size:12px;margin:0 0 15px}
.site .welcome-intro h1{color:white;font:500 clamp(54px,6.3vw,96px)/1.04 Georgia,serif;letter-spacing:-.045em;margin:0;padding:0}
.site .welcome-intro h1 span{display:block;color:#ffcea5;letter-spacing:-.025em;font-size:clamp(24px,2.5vw,36px);line-height:1.2;margin:8px 0 22px}
.site .welcome-copy p:not(.eyebrow){color:#e3e7ed;font-size:clamp(17px,1.42vw,21px);line-height:1.5;margin:12px 0;max-width:31em}
.site .welcome-intro .actions{margin-top:24px;gap:12px}
.site .welcome-intro .btn,.site .welcome-connect .btn{font-size:16px;min-height:48px;padding:13px 20px}
.site .welcome-intro .primary{background:#ad491a;color:#fff}
.site .welcome-intro .primary:hover{background:#913b14}
.site .welcome-photo{align-self:stretch;position:relative;min-width:0}
.site .welcome-photo img{width:100%;height:100%;position:absolute;inset:0;object-fit:cover;object-position:50% 15%;mask-image:linear-gradient(to right,transparent,#000 17%)}
.site .welcome-work{padding:clamp(32px,4vw,60px) 0}
.site .welcome-work h2,.site .welcome-connect h2{font:500 clamp(34px,3.8vw,56px)/1.1 Georgia,serif;letter-spacing:-.035em;margin:0 0 26px;padding:0}
.site .welcome-stories{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(18px,3vw,42px)}
.site .welcome-story{display:flex;flex-direction:column;border-top:2px solid #b86134;padding:19px 0 0}
.site .welcome-story .eyebrow{font-size:11px;color:#8f441e;margin:0 0 9px}
.site .welcome-story h3{margin:0;color:#101b2c;font:500 clamp(24px,2.1vw,31px)/1.16 Georgia,serif;letter-spacing:-.02em;text-wrap:balance}
.site .welcome-story p:not(.eyebrow),.site .welcome-connect p{font-size:17px;line-height:1.58;margin:14px 0;color:#354355}
.site .welcome-story a{margin-top:auto;color:#8e3d15!important;font-size:16px;display:flex;align-items:center;font-weight:650;min-height:44px}
.site .welcome-story a:hover{text-decoration:underline}
.site .welcome-connect{background:#101b2c;padding:clamp(32px,4vw,60px) 0}
.site .welcome-connect h2{color:#fff;margin-bottom:12px}
.site .welcome-connect p{color:#e3e7ed;max-width:62ch;font-size:18px}
.site .welcome-connect .actions{margin-top:22px;gap:12px}
.site .welcome-connect .btn.ghost,.site .welcome-intro .btn.ghost{color:#fff!important;border-color:#aab4c3}
.site .welcome-connect .ghost:hover,.site .welcome-intro .ghost:hover{background:#25354c}
.site .welcome-page :is(a,summary):focus-visible{outline:3px solid #cf773c;outline-offset:3px}
.site .welcome-directory{margin-top:24px;border-top:1px solid #cfc2b3}
.site .welcome-directory summary{padding:19px 0 6px;cursor:pointer;color:#263749;font-size:18px;font-weight:650}
.site .welcome-directory h2{font-size:32px;margin:32px 0 18px}
.site .welcome-directory .welcome-quick-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
@media(max-width:900px){
 .site .welcome-intro .jr-wrap{grid-template-columns:60fr 40fr}
 .site .welcome-photo img{object-fit:contain;object-position:center}
 .site .welcome-stories{grid-template-columns:1fr}
 .site .welcome-directory .welcome-card-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media(max-width:700px){
 .site .welcome-intro .jr-wrap,.site .welcome-directory .welcome-card-grid{grid-template-columns:1fr}
 .site .welcome-photo{grid-row:1;width:min(100%,370px);height:clamp(175px,54vw,228px);justify-self:center}
 .site .welcome-photo img{object-fit:cover;object-position:50% 12%;mask-image:linear-gradient(#000 77%,transparent)}
 .site .welcome-copy{padding:10px 0 30px}
 .site .welcome-intro h1{font-size:clamp(42px,12vw,56px)}
 .site .welcome-intro h1 span{font-size:clamp(20px,5.6vw,26px);margin-bottom:16px}
 .site .welcome-copy p:not(.eyebrow){font-size:16px}
 .site .welcome-page .actions .btn{flex:1 1 155px;font-size:15px;padding:12px}
}
</style>
"""


def welcome() -> str:
    stories = "".join(
        f'<article class="welcome-story"><p class="eyebrow">{escape(category)}</p>'
        f'<h3>{escape(title)}</h3><p>{escape(body)}</p>'
        f'<a target="_self" href="{escape(URL[key])}" data-hq-event="welcome_case_{key.replace("-", "_")}">{escape(action)} →</a></article>'
        for key, category, title, body, action in _CASES
    )
    cards = "".join(
        f'<article class="card welcome-card welcome-card--{route}">{card_header(category)}'
        f'<h3>{escape(title)}</h3><p>{escape(description)}</p>'
        f'<a class="btn text" href="?page={route}" target="_self" data-hq-event="welcome_{route.replace("-", "_")}">{escape(action)} →</a></article>'
        for category, title, description, route, action in _GUIDE
    )
    return f'''{nav("welcome")}{WELCOME_CARD_CSS}{_STYLE}<main class="welcome-page">
<section class="welcome-intro" data-analytics-section="welcome-introduction"><div class="jr-wrap">
<div class="welcome-copy">
<p class="eyebrow">{escape(PUBLIC_LOCATION)}</p>
<h1>Hi, I’m Jair.<span>Enterprise AI &amp; Data Leader</span></h1>
<p>I’m glad we connected. My work in AI began with IBM Watson in Poland and took me to Kimberly-Clark and Volvo Trucks. Most recently, I led the AI &amp; Data Center of Excellence at MSX International.</p>
<p>I’m looking for my next senior AI and data leadership role in Sweden. I’m also open to advisory work.</p>
<div class="actions">
<a class="btn primary" href="{escape(URL["career"])}" target="_self" data-hq-event="welcome_hero_career">My career →</a>
<a class="btn ghost" href="{escape(URL["downloads"])}" target="_self" data-hq-event="welcome_hero_cv">View my CV →</a>
</div></div>
<div class="welcome-photo"><img src="{escape(HOME_STUDIO_URI or HERO_URI)}" alt="Jair Ribeiro" width="1440" height="1440" loading="eager" fetchpriority="high"></div>
</div></section>
<section class="welcome-work paper" data-analytics-section="welcome-portfolio-guide"><div class="jr-wrap">
<h2>Three questions I’ve worked on</h2><div class="welcome-stories">{stories}</div>
<details class="welcome-directory"><summary>Explore the rest of my portfolio</summary>
<h2>Experience, writing and advisory work</h2>
<div class="grid3 welcome-card-grid">{cards}</div>
<section data-analytics-section="welcome-quick-links"><h2>More ways to get to know me</h2>
<div class="grid3 welcome-quick-grid welcome-card-grid">
<article class="card welcome-card welcome-card--cv">{card_header("Career profile")}<h3>CV downloads</h3><p>Choose the CV that suits you, including my Leadership Perspective.</p><a class="btn text" href="?page=cv" target="_self" data-hq-event="welcome_cv">View CV options →</a></article>
<article class="card welcome-card welcome-card--readers">{card_header("Reading")}<h3>Reader Library</h3><p>Register for free to access full briefings and selected publications.</p><a class="btn text" href="?page=readers" target="_self" data-hq-event="welcome_readers">Open the library →</a></article>
<article class="card welcome-card welcome-card--contact">{card_header("Contact")}<h3>Get in touch</h3><p>Find my contact details or share my profile with a colleague.</p><a class="btn text" href="?page=contact" target="_self" data-hq-event="welcome_contact">Contact options →</a></article>
<article class="card welcome-card welcome-card--presence">{card_header("Speaking")}<h3>Talks and interviews</h3><p>Watch conference talks and panel discussions or browse my published interviews.</p><a class="btn text" href="?page=presence" target="_self" data-hq-event="welcome_presence">See public appearances →</a></article>
</div></section></details>
</div></section>
<section class="welcome-connect" data-analytics-section="welcome-connect"><div class="jr-wrap">
<h2>What are you working on?</h2>
<p>If you’re weighing up an AI investment or trying to get a pilot into everyday use, I’d be happy to compare notes.</p>
<p>If you know someone building an AI or data team in Sweden, I’d appreciate a name or a quick introduction.</p>
<div class="actions"><a class="btn ghost" href="mailto:{EMAIL}" data-hq-event="email_welcome">Email me →</a><a class="btn ghost" href="{LINKEDIN}" target="_blank" rel="noopener" data-hq-event="linkedin_welcome">Find me on LinkedIn ↗</a></div>
</div></section>
</main>{footer()}'''

from __future__ import annotations

from html import escape

from career_facts import MSX_PUBLIC_DATES, PROFILE_TECH_YEARS, PUBLIC_LOCATION, VOLVO_AI_INITIATIVES, VOLVO_AI_LEARNING_SESSIONS
from home_employer_strip import home_employer_strip
from site_journey import URL
from page_home_featured import home_featured_article
from portfolio_operating_evidence import home_evidence
from site_assets import CV_URI, EMAIL, HERO_URI, LINKEDIN
from site_components import CV_DOWNLOAD_NAME, footer, nav
from site_media import HOME_STUDIO_URI


# Included only in the Home document. Retain the shared navigation and its
# account links, mobile disclosure and keyboard behaviour.
_HOME_STYLE = """
<style>
.site .nav .brand img,.site .nav .brand span{display:none}
.site .nav .brand strong{font:500 clamp(23px,2.1vw,32px)/1.15 Georgia,serif;letter-spacing:-.035em;color:#fff}
.site .nav .navin{width:min(89%,1450px)}
.site .nav .links .link{font-size:clamp(13px,1.08vw,17px);font-weight:550}
.site .nav .links .link.on{color:#ffcca3!important;background:transparent;box-shadow:inset 0 -2px #e08c51}
.site .hero.home-hero,.site .home-hero .home-studio-portrait{background:#000;box-shadow:none}
.site .hero.home-hero>.heroin{
  max-width:1630px;margin:auto;min-height:clamp(435px,35vw,565px);
  grid-template-columns:minmax(0,55fr) minmax(0,45fr)
}
.site .hero.home-hero .heroin>div:first-child{padding:38px 3% 40px 10%}
.site .home-hero .eyebrow{font-size:clamp(11px,1vw,15px);line-height:1.55;letter-spacing:.13em;color:#ffc18d;margin:0 0 16px}
.site .hero.home-hero h1{font-size:clamp(54px,6.45vw,103px);line-height:1.02;padding:0}
.site .home-hero h1 span{margin-top:7px;font-size:.52em;letter-spacing:-.03em;color:#ffcea5;line-height:1.12}
.site .home-hero .deck{font-size:clamp(17px,1.57vw,25px);line-height:1.45;color:#e3e7ed;margin:22px 0 0;max-width:29em}
.site .home-hero .actions{gap:14px;margin-top:28px;width:100%}
.site .home-hero .btn{font-size:clamp(14px,1.16vw,18px);font-weight:650;line-height:1.3;gap:14px;min-height:48px;padding:14px clamp(14px,1.55vw,24px)}
.site .home-hero .primary{background:#ad491a}
.site .home-hero .primary:hover{background:#903911}
.site .home-hero .ghost{border-color:#919baa}
.site .home-hero .ghost:hover{background:#1b263b}
.site .home-hero .btn:focus-visible{outline:3px solid #ffcea5;outline-offset:4px}
.site .hero.home-hero .home-studio-portrait{min-height:0;height:auto;position:relative;align-self:stretch}
.site .hero.home-hero .home-studio-portrait img{
  position:absolute;inset:0;min-height:0;width:100%;height:100%;background:transparent;
  object-fit:cover;object-position:50% 18%;
  -webkit-mask-image:linear-gradient(to right,transparent,#000 18%);
  mask-image:linear-gradient(to right,transparent,#000 18%)
}
.site .home-scope{background:#101b2c;color:white}
.site .home-scope .scope-inner{width:min(89%,1450px);margin:auto}
.site .home-scope .scope-intro{
  display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;
  gap:4px 20px;padding:14px 0 11px;border-bottom:1px solid #39465a
}
.site .home-scope .scope-intro h2{
  color:#fffaf4;font:500 clamp(20px,1.8vw,28px)/1.22 Georgia,serif;
  letter-spacing:-.02em;text-wrap:balance;margin:0;padding:0
}
.site .home-scope .scope-intro a{
  display:inline-flex;align-items:center;gap:8px;min-height:36px;
  color:#ffcca3;font-size:15px;font-weight:600;line-height:1.4;text-decoration:none
}
.site .home-scope .scope-intro a:hover{text-decoration:underline;text-underline-offset:4px}
.site .home-scope .scope-intro a:focus-visible{outline:2px solid #ffcca3;outline-offset:3px}
.site .home-scope .scope-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));padding:clamp(18px,1.5vw,26px) 0}
.site .home-scope .scope-item{padding-right:16px}
.site .home-scope .scope-item+.scope-item{padding-left:clamp(14px,1.7vw,28px);border-left:1px solid #495569}
.site .home-scope .scope-item:last-child{padding-right:0}
.site .home-scope .scope-value{display:block;color:#ffcca3;font:500 clamp(40px,3.8vw,62px)/1 Georgia,serif;letter-spacing:-.035em}
.site .home-scope strong{display:block;font-size:clamp(16px,1.35vw,22px);line-height:1.3;margin:10px 0 5px}
.site .home-scope p{font-size:clamp(14px,1.1vw,18px);line-height:1.42;margin:0;color:#ced6e2}
@media(max-width:1050px){
  .site .nav .navin{width:calc(100% - 38px)}
  .site .nav .links .link{padding:9px 6px}
  .site .hero.home-hero .heroin>div:first-child{padding:34px 0 34px 6%}
  .site .home-hero .actions{gap:9px}
  .site .home-hero .btn{gap:8px;font-size:13px;padding:12px}
  .site .home-scope .scope-inner{width:93%}
}
@media(min-width:701px) and (max-width:1050px){
  .site .home-scope .scope-grid{grid-template-columns:repeat(2,minmax(0,1fr));padding:10px 0}
  .site .home-scope .scope-item,.site .home-scope .scope-item+.scope-item{padding:18px 20px}
  .site .home-scope .scope-item:nth-child(odd){border-left:0;padding-left:0}
  .site .home-scope .scope-item:nth-child(n+3){border-top:1px solid #495569}
}
@media(max-width:820px){
  .site .nav .navin>.links{flex-basis:490px!important}
  .site .nav .links .link{font-size:12px;padding:8px 4px}
  .site .home-hero .btn{font-size:12px;padding:10px;gap:6px}
}
@media(max-width:700px){
  .site .home-hero,.site .home-scope{container-type:inline-size}
  .site .hero.home-hero>.heroin{grid-template-columns:minmax(0,1fr);min-height:0}
  .site .hero.home-hero .home-studio-portrait{grid-row:1;height:clamp(188px,58vw,270px);height:clamp(188px,58cqi,270px);width:84%;max-width:392px;justify-self:center}
  .site .hero.home-hero .home-studio-portrait img{
    object-position:center 12%;
    -webkit-mask-image:linear-gradient(#000 78%,transparent);
    mask-image:linear-gradient(#000 78%,transparent)
  }
  .site .hero.home-hero .home-studio-portrait::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,#000,transparent 16%,transparent 84%,#000);pointer-events:none}
  .site .hero.home-hero .heroin>div:first-child{padding:10px 6% 26px}
  .site .home-hero .eyebrow{font-size:10px;letter-spacing:.07em;margin-bottom:9px;text-wrap:balance}
  .site .hero.home-hero h1{font-size:clamp(41px,12.4vw,60px);font-size:clamp(41px,12.4cqi,60px)}
  .site .home-hero h1 span{font-size:clamp(22px,6.4vw,32px);font-size:clamp(22px,6.4cqi,32px)}
  .site .hero.home-hero .deck{font-size:16px;line-height:1.45;margin-top:15px;max-width:100%}
  .site .home-hero .actions{margin-top:19px}
  .site .hero.home-hero .btn{flex:1 1 205px;font-size:15px;gap:12px;padding:12px}
  .site .home-scope .scope-inner{width:88%}
  .site .home-scope .scope-intro{padding:18px 0 6px}
  .site .home-scope .scope-intro a{font-size:14px;min-height:44px}
  .site .home-scope .scope-grid{grid-template-columns:1fr;padding:4px 0}
  .site .home-scope .scope-item,.site .home-scope .scope-item+.scope-item{
    display:grid;grid-template-columns:29% 1fr;align-items:center;gap:14px;padding:16px 0;border-left:0
  }
  .site .home-scope .scope-item+.scope-item{border-top:1px solid #495569}
  .site .home-scope .scope-value{font-size:28px;font-size:clamp(26px,8cqi,39px)}
  .site .home-scope strong{margin:0 0 4px;font-size:15px}
  .site .home-scope p{font-size:13px}
}
</style>
"""


def _leadership_scope() -> str:
    figures = (
        ("ai-portfolio-decisions", URL["ai-portfolio-decisions"], "80+", "Shared priorities", "AI opportunities I brought into one portfolio so business teams could compare value, risk and readiness"),
        ("ai-initiatives", URL["career"] + "#role-volvo-group", VOLVO_AI_INITIATIVES, "AI projects and prototypes", "AI initiatives, proofs of concept and projects I helped shape across my AI leadership roles"),
        ("operational-governance", URL["operational-governance"], "4,000+", "Analytics operations", "People served by the Power BI Premium capacity I managed, balancing demand, cost and reliability"),
        ("ai-adoption-learning", URL["ai-adoption-learning"], VOLVO_AI_LEARNING_SESSIONS, "Practical AI skills", "Sessions, workshops and hackathons I led to help international teams apply AI to everyday tasks"),
    )
    items = "".join(
        f'<a class="scope-item" target="_self" href="{escape(href, quote=True)}" data-hq-event="home_case_{key}"><span class="scope-value">{value}</span>'
        f'<div><strong>{label}</strong><p>{detail}</p></div></a>'
        for key, href, value, label, detail in figures
    )
    return (
        '<section class="home-scope" aria-labelledby="home-scope-title" '
        'data-analytics-section="home-leadership-scope">'
        '<div class="scope-inner"><div class="scope-intro">'
        '<h2 id="home-scope-title">Four examples of what I’ve led in AI and data</h2>'
        '<a href="?page=impact&amp;chapter=people" target="_self" data-hq-event="home_leadership_scope">'
        'Explore more of my portfolio <span aria-hidden="true">→</span></a></div>'
        f'<div class="scope-grid">{items}</div></div></section>'
    )


def home() -> str:
    return f'''{nav("home")}{_HOME_STYLE}<main>
<section class="hero home-hero" data-portfolio-release="operating-evidence-2.0">
  <div class="container heroin">
    <div>
      <p class="eyebrow">{PUBLIC_LOCATION} · {PROFILE_TECH_YEARS} years in technology</p>
      <h1>Jair Ribeiro<span>Enterprise AI &amp; Data Leader</span></h1>
      <p class="deck">I lead AI and data initiatives with the teams responsible for products, services and operations. Together we decide where AI can help, redesign the work and measure what changes for employees and customers.</p>
      <div class="actions">
        <a class="btn primary" href="{URL['cases']}" target="_self" data-hq-event="impact_home">See leadership cases <span aria-hidden="true">→</span></a>
        <a class="btn ghost" href="{escape(CV_URI, quote=True)}" download="{CV_DOWNLOAD_NAME}" data-hq-event="cv_download_executive_home" aria-label="Download Executive CV (PDF)">Download Executive CV <span aria-hidden="true">↓</span></a>
      </div>
    </div>
    <div class="portrait home-studio-portrait">
      <img src="{HOME_STUDIO_URI or HERO_URI}" alt="Jair Ribeiro in a navy suit, studio portrait" width="1440" height="1440" loading="eager" fetchpriority="high" decoding="async">
    </div>
  </div>
</section>
{_leadership_scope()}
{home_employer_strip()}

{home_evidence()}

{home_featured_article(instant=True)}

<section class="cta"><div class="container ctain"><div><h2>What would you like to change?</h2><p>Whether you want to spot problems sooner, help your teams use AI with confidence or give customers faster answers, I’d be glad to talk about what that would take in your organisation.</p></div><div class="actions"><a class="btn ghost" href="mailto:{escape(EMAIL, quote=True)}" data-hq-event="email_home_conversation">Get in touch →</a><a class="btn ghost" href="{LINKEDIN}" target="_blank" rel="noopener" data-hq-event="linkedin_home_final">LinkedIn ↗</a><a class="btn ghost" href="?page=cv" target="_self" data-hq-event="cv_choices_home">Contact &amp; CV →</a></div></div></section>
</main>{footer()}'''

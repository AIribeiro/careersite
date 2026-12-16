"""Public AI leadership: selected operating evidence before career breadth.

Employer-neutral cases show substantive contributions, delivered results and realistic
scope. Employment history and role dates come from approved public career facts.
"""
from __future__ import annotations

from portfolio_operating_evidence import impact_evidence, case_cards
from site_journey import CASES, LABEL, related, query
from site_components import nav, footer
from about_next_navigation import portfolio_next_navigation
from career_facts import (
    MSX_PUBLIC_DATES, MSX_ROADMAP, VOLVO_AI_INITIATIVES,
    VOLVO_CURRENT_DATES, VOLVO_SENIOR_AI_DATES, KIMBERLY_DATES,
)

CLAES_LINKEDIN = "https://se.linkedin.com/in/claes-sandros-1a795512"
ANNA_LINKEDIN = "https://se.linkedin.com/in/annaborjesson"


# Native HTML/CSS preserves diagram labels and connectors across Streamlit clients.
LEADERSHIP_RELATIONSHIP_MAP = '''<figure class="card leadership-relationship-map" aria-labelledby="leadership-map-title" aria-describedby="leadership-map-caption">
<style>
.site .leadership-relationship-map{margin:20px 0 0;padding:clamp(18px,3vw,34px);border:1px solid #d6d8d8;border-radius:16px;background:#fffdf8;text-align:center;min-width:0}
.site .leadership-relationship-map .map-title{margin:0 0 24px;color:var(--copper);font-size:10px;font-weight:900;letter-spacing:.16em;text-transform:uppercase}
.site .leadership-relationship-map .map-stage{max-width:820px;margin:auto;--map-line:#8795a7;--map-accent:#a75d37;--map-gap:14px}
.site .leadership-relationship-map .map-node{min-width:0;border:1.5px solid #a0aab6;border-radius:10px;background:#f0f2f4;padding:15px 9px;display:flex;flex-direction:column;justify-content:center;align-items:center;color:#182332;line-height:1.35;overflow-wrap:normal}
.site .leadership-relationship-map .map-node strong{display:block;font-size:clamp(14px,1.65vw,19px);font-weight:750}
.site .leadership-relationship-map .map-node span{display:block;margin-top:3px;font-size:clamp(12px,1.45vw,16px);color:#445363}
.site .leadership-relationship-map .map-executive{width:min(72%,440px);margin:auto;padding:17px 12px;border-color:#78879a;background:#eceff2}
.site .leadership-relationship-map .map-ai{width:min(86%,510px);margin:auto;padding:17px 10px;border:2px solid var(--map-accent);background:#f6e8df}
.site .leadership-relationship-map .map-executive strong,.site .leadership-relationship-map .map-ai strong{font-size:clamp(17px,2.1vw,24px)}
.site .leadership-relationship-map .map-trunk{height:28px;width:0;border-left:2px dashed var(--map-line);margin:auto}
.site .leadership-relationship-map .map-trunk.accent{border-color:var(--map-accent)}
.site .leadership-relationship-map .map-branches{position:relative;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:var(--map-gap);padding-top:24px}
.site .leadership-relationship-map .map-branches::before{content:"";position:absolute;top:0;left:calc((100% - 42px)/8);right:calc((100% - 42px)/8);border-top:2px dashed var(--map-accent)}
.site .leadership-relationship-map .map-branch{position:relative;min-width:0;display:grid;grid-template-rows:minmax(83px,auto) 30px minmax(83px,auto)}
.site .leadership-relationship-map .map-branch::before{content:"";position:absolute;left:50%;top:-24px;height:24px;border-left:2px dashed var(--map-accent)}
.site .leadership-relationship-map .map-leader{background:#edf0f3}
.site .leadership-relationship-map .map-branch.engineering .map-leader{background:#f6e8df;border-color:#b77a57}
.site .leadership-relationship-map .map-team{background:#f8f8f7}
.site .leadership-relationship-map .map-team span{margin:0;color:#253343;font-size:clamp(12px,1.45vw,16px);font-weight:550}
.site .leadership-relationship-map .map-team-line{height:100%;width:0;border-left:2px dashed var(--map-line);margin:auto}
.site .leadership-relationship-map .map-legend{display:flex;align-items:center;justify-content:center;gap:10px;margin:24px auto 0;color:#445363;font-size:13px;line-height:1.45}
.site .leadership-relationship-map .map-legend-line{flex:0 0 35px;border-top:2px dashed var(--map-line)}
.site .leadership-relationship-map figcaption{margin:14px auto 0;color:var(--muted);font-size:13px;line-height:1.5}
@media(max-width:620px),(max-device-width:620px){
.site .leadership-relationship-map .map-stage{--map-gap:28px}
.site .leadership-relationship-map .map-branches{grid-template-columns:repeat(2,minmax(0,1fr));gap:20px var(--map-gap);grid-auto-rows:1fr;padding-top:8px}
.site .leadership-relationship-map .map-branches::before{top:0;bottom:calc(50% - 54px);left:50%;right:auto;border-top:0;border-left:2px dashed var(--map-accent)}
.site .leadership-relationship-map .map-branch{grid-template-rows:minmax(74px,auto) 22px minmax(66px,auto)}
.site .leadership-relationship-map .map-branch::before{top:36px;height:0;width:14px;border-left:0;border-top:2px dashed var(--map-accent)}
.site .leadership-relationship-map .map-branch:nth-child(odd)::before{left:100%}
.site .leadership-relationship-map .map-branch:nth-child(even)::before{left:-14px}
.site .leadership-relationship-map .map-node{padding:10px 5px}
.site .leadership-relationship-map .map-executive,.site .leadership-relationship-map .map-ai{width:100%;padding:14px 8px}
}
</style>
<p class="map-title" id="leadership-map-title">Illustrative leadership relationships</p>
<div class="map-stage">
<div class="map-node map-executive"><strong>Executive Leadership</strong><span>Enterprise direction</span></div>
<div class="map-trunk" aria-hidden="true"></div>
<div class="map-node map-ai"><strong>AI &amp; Data Leadership</strong><span>Strategy · People · Governance · Execution</span></div>
<div class="map-trunk accent" aria-hidden="true"></div>
<div class="map-branches">
<div class="map-branch"><div class="map-node map-leader"><strong>Business</strong><span>Leaders</span></div><div class="map-team-line" aria-hidden="true"></div><div class="map-node map-team"><span>Commercial<br>Teams</span></div></div>
<div class="map-branch engineering"><div class="map-node map-leader"><strong>Engineering</strong><span>Leaders</span></div><div class="map-team-line" aria-hidden="true"></div><div class="map-node map-team"><span>Engineering<br>Teams</span></div></div>
<div class="map-branch"><div class="map-node map-leader"><strong>Data &amp; AI</strong><span>Leaders</span></div><div class="map-team-line" aria-hidden="true"></div><div class="map-node map-team"><span>AI &amp; Analytics<br>Teams</span></div></div>
<div class="map-branch"><div class="map-node map-leader"><strong>Functional</strong><span>Leaders</span></div><div class="map-team-line" aria-hidden="true"></div><div class="map-node map-team"><span>Operational<br>Teams</span></div></div>
</div>
<div class="map-legend"><span class="map-legend-line" aria-hidden="true"></span><span>Functional leadership and coordination</span></div>
</div>
<figcaption id="leadership-map-caption">Illustrative enterprise leadership relationships, not a formal reporting hierarchy.</figcaption>
</figure>'''


def _hero(title: str, eyebrow: str) -> str:
    return (f'<section class="pagehero"><div class="container"><p class="eyebrow">{eyebrow}</p>'
            f'<h1>{title}</h1></div></section>')


def impact() -> str:
    chapter = query().get("chapter")
    if chapter == "career":
        body = (_hero("My career in AI and data", "Career guide · 01 / 05")
                + '<div class="container">' + related("about") + '</div>' + _career())
    elif chapter == "people":
        body = (_hero("How I lead", "Career guide · 03 / 05") + _people()
                + '<div class="container">' + related("ai-data-governance", "recommendations") + '</div>')
    elif chapter in CASES:
        card = case_cards()[chapter].replace('<details ', '<details open ', 1)
        body = (_hero(LABEL[chapter], "Leadership cases")
                + '<section class="section paper"><div class="container jr-single">' + card + '</div></section>')
    else:
        body = _intro() + impact_evidence()
        # Existing links to the original long page and its anchors remain valid.
        if chapter != "cases":
            body += _people() + _career() + _references()
    return f'''{nav("impact")}<main>{body}{portfolio_next_navigation("impact")}</main>{footer()}'''


def _intro() -> str:
    return f'''<section class="pagehero"><div class="container">
<p class="eyebrow">AI Leadership</p>
<h1>What I led, built and changed.</h1>
<p>I lead AI and data work across strategy, product development, governance and adoption. Client engagement and commercial accountability are part of that experience. I set direction with business and engineering leaders, bring multidisciplinary teams together around shared delivery priorities, and develop the people who will own the work. The cases below show what that looks like in practice.</p>
<div class="actions"><a class="btn primary" href="#operating-evidence" target="_self" data-hq-event="impact_hero_cases">Selected cases →</a><a class="btn ghost" href="?page=ai-data-governance" target="_self" data-hq-event="impact_hero_governance">Governance approach →</a></div>
</div></section>'''


def _people() -> str:
    return f'''<section class="section white" id="leadership-scope" data-analytics-section="impact-leadership-scope" aria-labelledby="leadership-scope-title"><div class="container"><div class="head"><div><p class="eyebrow">Leadership scope &amp; organizational responsibility</p><h2 id="leadership-scope-title">Leading people, delivery and business performance.</h2></div><p>I take responsibility for the commitments we make, the resources we work with and the delivery of the work. I lead through business managers, engineering leaders and distributed teams, with clear priorities and ownership.</p></div><div class="grid3"><article class="card" style="min-width:0;padding:clamp(16px,2vw,24px)"><span class="org">01 · Direction</span><h3>Client &amp; executive relationships</h3><p>Set direction with business and engineering leaders, agree delivery commitments and keep clients and stakeholders informed throughout the engagement.</p></article>
<article class="card" style="min-width:0;padding:clamp(16px,2vw,24px)"><span class="org">02 · Technical delivery</span><h3>Engineering &amp; solution delivery</h3><p>Lead specialists through requirements, architecture, development and testing, making decisions on dependencies and technical trade-offs together.</p></article>
<article class="card" style="min-width:0;padding:clamp(16px,2vw,24px)"><span class="org">03 · People</span><h3>Multidisciplinary leadership</h3><p>Lead business, engineering and data teams across locations, coach people and develop practical AI skills and local ownership through enablement networks.</p></article>
<article class="card" style="min-width:0;padding:clamp(16px,2vw,24px)"><span class="org">04 · Governance</span><h3>Delivery governance &amp; accountability</h3><p>Manage scope, risks, changes and dependencies, with clear decision rights, delivery checkpoints and escalation paths.</p></article>
<article class="card" style="min-width:0;padding:clamp(16px,2vw,24px)"><span class="org">05 · Priorities</span><h3>Commercial &amp; resource accountability</h3><p>Plan delivery around project costs, available resources, expected business value, technical feasibility and readiness. Use these factors to set investment priorities.</p></article>
<article class="card" style="min-width:0;padding:clamp(16px,2vw,24px)"><span class="org">06 · Execution</span><h3>End-to-end execution</h3><p>Lead the work from business objectives through solution delivery and adoption, bringing teams together around value realization and operational ownership.</p></article></div>{LEADERSHIP_RELATIONSHIP_MAP}</div></section>'''


def _career() -> str:
    return f'''<section class="section white" id="career-experience"><div class="container">
<div class="head"><div><p class="eyebrow">Experience by mandate</p><h2>Where the work took place.</h2></div><p>Selected mandates and contributions across client engagements, enterprise AI, Data and Analytics. My CV brings the complete career chronology, leadership approach and signature work together.</p></div>
<div class="grid3 career-mandates-grid">
<article class="card" id="role-msx"><span class="org">MSX International · {MSX_PUBLIC_DATES.replace(' - ', ' – ')}</span><span class="career-mandate-location">Göteborg, Sweden</span><h3>AI &amp; Data CoE Director</h3><p>I led the work to establish the enterprise AI &amp; Data CoE across functions and Value Streams. I consolidated 80+ opportunities into one portfolio and led the assessment, requirements, design, development and implementation work for dozens of leadership-sponsored opportunities. Working with executive sponsors, business managers and engineering leaders, I set investment and delivery criteria covering business value, resources, feasibility, risk and readiness. I introduced lifecycle checkpoints, RACI materials, a seven-pillar assessment and a {MSX_ROADMAP.replace('-', '–')} maturity roadmap, alongside governance, AI literacy and Champions foundations for distributed delivery ownership.</p>{related('ai-portfolio-decisions', 'ai-data-governance')}</article>
<article class="card" id="role-volvo-trucks"><span class="org">Volvo Group / Volvo Trucks · {VOLVO_CURRENT_DATES.replace(' - ', ' – ')}</span><span class="career-mandate-location">Göteborg, Sweden</span><h3>Data Analytics and AI Leader</h3><p>I led business-facing AI and analytics across warranty, sales and aftermarket, gaining experience with connected-vehicle operations. Together with business managers, engineering leaders and Digital &amp; IT teams, I directed requirements, development, testing and adoption planning for GenAI prototypes, Copilot and agent initiatives. I also owned the technical and business responsibilities for Power BI Premium capacity serving more than 4,000 users, balancing business demand, capacity, support and costs.</p>{related('operational-governance', 'volvo-manager')}</article>
<article class="card" id="role-kimberly-clark"><span class="org">Kimberly-Clark · {KIMBERLY_DATES.replace(' - ', ' – ')}</span><span class="career-mandate-location">Kraków, Poland</span><h3>AI Strategist · EMEA</h3><p>I reported directly to the Chief Data &amp; Analytics Officer and led AI and data science value discovery and realization across EMEA. As an advisor to business leaders in manufacturing, supply chain, logistics, sales and marketing, I used value engineering to define the business problem, assess expected returns and feasibility, and connect investment decisions with adoption readiness.</p>{related('people')}</article>
<article class="card" id="role-volvo-group"><span class="org">Volvo Group · {VOLVO_SENIOR_AI_DATES.replace(' - ', ' – ')}</span><span class="career-mandate-location">Wrocław, Poland</span><h3>Senior AI Business Expert</h3><p>I led business requirements and product management in the AI &amp; ML CoE, bringing regional business stakeholders and technical specialists together to define product scope, technology choices, resource needs and delivery plans. I drove practical AI adoption across international teams and delivered 100+ AI learning sessions for executives, engineers and business teams. Across my two Volvo AI roles, I shaped and supported {VOLVO_AI_INITIATIVES} AI initiatives, proofs of concept and projects.</p>{related('ai-adoption-learning')}</article>
<article class="card" id="role-ibm"><span class="org">IBM · Jul 2016 – Jun 2018</span><span class="career-mandate-location">Wrocław, Poland</span><h3>Cloud &amp; AI Project Manager · Watson Solution Designer</h3><p>I led client-facing technology engagements and was accountable for project performance, scope, costs, schedules, contractual deliverables and resources, including subcontractors. I managed delivery risks and changes, directed technical teams and maintained regular communication with clients. As a data-center migration wave manager, I allocated resources and maintained RAID logs. I developed customer-facing infrastructure solutions and cost cases, led AI and Cloud teams, and advised sales on IBM Watson solutions using IBM Design Thinking.</p>{related('client-engagement-delivery', 'about')}</article>
</div>
<p id="role-hpe" class="muted" style="margin-top:20px;max-width:1050px;line-height:1.7"><strong>Technical foundation — and where it still matters.</strong> My career began in hands-on systems administration and senior IT engineering, followed by enterprise infrastructure and cloud services at HPE in Milano, Italy, and IBM in Wrocław, Poland. My AI experience began with IBM Watson in Poland in 2016. I have worked with Azure, AWS and Databricks and engage directly with developers and IT teams on requirements, architecture, testing, delivery trade-offs, data dependencies, feasibility, quality and cost. I have also led GenAI prototype work, including testing multilingual customer-interview analysis and what it would take to operate the solution beyond a demonstration. <a href="?page=about" target="_self">Career background →</a></p>
<div class="actions" data-analytics-section="impact-career-cv"><a class="btn dark" href="?page=cv" target="_self" data-hq-event="cv_choices_impact_mandates">View leadership profile &amp; CVs →</a><a class="btn dark" href="app/static/Jair_Ribeiro_CV_Leadership_Perspective.pdf" download="Jair_Ribeiro_CV_Leadership_Perspective.pdf" data-hq-event="cv_download_leadership_perspective_impact">Leadership Perspective PDF ↓</a></div>
</div></section>'''


def _references() -> str:
    return f'''<section class="section soft" id="leadership-references" data-analytics-section="impact-leadership-references"><div class="container">
<div class="head"><div><p class="eyebrow">Leadership references</p><h2>Comments from people I worked with.</h2></div><p>Published professional recommendations from senior colleagues.</p></div>
<div class="principles">
<article class="principle"><span>Direct manager · Volvo Trucks</span><h3>Claes Sandros</h3><p><strong>Acting Head of Data and Vice President Data, Analytics &amp; AI, Volvo Trucks</strong></p><p style="font:500 18px/1.5 Georgia,serif;color:var(--ink);margin-top:20px">“What truly impressed me was his ability to combine deep analytical knowledge with strategic thinking and a collaborative mindset.”</p><div class="proof"><a href="{CLAES_LINKEDIN}" target="_blank" rel="noopener" data-hq-event="reference_claes_impact">LinkedIn profile ↗</a></div></article>
<article class="principle"><span>Senior cross-functional colleague · Volvo Group</span><h3>Anna Börjesson Sandberg</h3><p><strong>VP, Digital Transformation, Volvo Group Trucks Technology</strong></p><p style="font:500 18px/1.5 Georgia,serif;color:var(--ink);margin-top:20px">“Jair continuously wanted to move towards the future of Data and AI and could always explain the purpose and next possible steps.”</p><div class="proof"><a href="{ANNA_LINKEDIN}" target="_blank" rel="noopener" data-hq-event="reference_anna_impact">LinkedIn profile ↗</a></div></article>
</div>
<div class="actions" style="margin-top:24px"><a class="btn dark" href="?page=about#recommendations" target="_self" data-hq-event="impact_to_all_recommendations">Read all professional recommendations →</a></div>
</div></section>'''

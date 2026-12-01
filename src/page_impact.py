"""Public AI leadership: selected operating evidence before career breadth.

Employer-neutral cases show substantive contributions, delivered results and realistic
scope. Employment history and role dates come from approved public career facts.
"""
from __future__ import annotations

from portfolio_operating_evidence import impact_evidence
from site_components import nav, footer
from about_next_navigation import portfolio_next_navigation
from career_facts import (
    MSX_PUBLIC_DATES, MSX_ROADMAP, VOLVO_AI_INITIATIVES,
    VOLVO_CURRENT_DATES, VOLVO_SENIOR_AI_DATES, KIMBERLY_DATES,
)

CLAES_LINKEDIN = "https://se.linkedin.com/in/claes-sandros-1a795512"
ANNA_LINKEDIN = "https://se.linkedin.com/in/annaborjesson"


def impact() -> str:
    return f'''{nav("impact")}<main>
<section class="pagehero"><div class="container">
<p class="eyebrow">AI Leadership</p>
<h1>What I led, built and changed.</h1>
<p>My work spans AI strategy, product development, portfolio decisions, governance and adoption. At Volvo and MSX, I led through business managers, engineering leaders, functional leads and multidisciplinary technical teams, setting direction, coordinating priorities, developing people and establishing accountable ways of working. The cases below show how that work took shape.</p>
<div class="actions"><a class="btn primary" href="#operating-evidence" target="_self" data-hq-event="impact_hero_cases">Selected cases →</a><a class="btn ghost" href="?page=ai-data-governance" target="_self" data-hq-event="impact_hero_governance">Governance approach →</a></div>
</div></section>

<section class="section white" id="leadership-scope" data-analytics-section="impact-leadership-scope" aria-labelledby="leadership-scope-title"><div class="container"><div class="head"><div><p class="eyebrow">Leadership scope &amp; organizational responsibility</p><h2 id="leadership-scope-title">Leading through people, across functions.</h2></div><p>At Volvo Trucks and MSX International, my leadership extended beyond individual projects to business managers, engineering leaders and distributed technical teams. The common thread was setting direction and organizing execution across a matrix.</p></div><div class="grid3"><article class="card" style="min-width:0;padding:clamp(16px,2vw,24px)"><span class="org">01 · Direction</span><h3>Leadership through leaders</h3><p>Set shared direction with business managers, engineering leaders and functional leads; coordinate priorities and delivery expectations.</p></article>
<article class="card" style="min-width:0;padding:clamp(16px,2vw,24px)"><span class="org">02 · Technical delivery</span><h3>Engineering &amp; technical leadership</h3><p>Guide technical teams and specialists on requirements, architecture discussions, testing and delivery trade-offs.</p></article>
<article class="card" style="min-width:0;padding:clamp(16px,2vw,24px)"><span class="org">03 · People</span><h3>People &amp; capability development</h3><p>Coach people and build practical AI skills, local ownership and distributed enablement networks.</p></article>
<article class="card" style="min-width:0;padding:clamp(16px,2vw,24px)"><span class="org">04 · Governance</span><h3>Operating models &amp; accountability</h3><p>Define decision rights, responsibilities, lifecycle checkpoints and escalation paths across functions.</p></article>
<article class="card" style="min-width:0;padding:clamp(16px,2vw,24px)"><span class="org">05 · Priorities</span><h3>Portfolio &amp; resource prioritization</h3><p>Connect business value, technical feasibility, delivery readiness and shared resource decisions.</p></article>
<article class="card" style="min-width:0;padding:clamp(16px,2vw,24px)"><span class="org">06 · Execution</span><h3>Enterprise execution</h3><p>Bring business, AI, data and engineering teams together around agreed priorities and accountable delivery.</p></article></div><div class="card" style="margin-top:20px;padding:clamp(16px,2vw,24px);text-align:center"><p class="eyebrow">Illustrative leadership relationships</p><div style="max-width:660px;margin:0 auto"><strong>Executive priorities</strong><p style="margin:5px 0">↓</p><h3 style="margin:6px 0">AI &amp; Data leadership</h3><p>Direction · priorities · governance · accountability</p><p style="margin:5px 0">↓</p><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px"><div style="border:1px dashed var(--line);border-radius:8px;padding:10px"><strong>Business managers</strong></div><div style="border:1px dashed var(--line);border-radius:8px;padding:10px"><strong>Engineering leaders</strong></div><div style="border:1px dashed var(--line);border-radius:8px;padding:10px"><strong>AI &amp; Data leads</strong></div><div style="border:1px dashed var(--line);border-radius:8px;padding:10px"><strong>Functional leaders</strong></div></div><p style="margin:8px 0">↓</p><strong>Business, engineering and multidisciplinary delivery teams</strong></div><p class="muted" style="margin:16px 0 0;font-size:.88rem">Functional leadership and coordination in a matrix; not a formal reporting chart.</p></div></div></section>

{impact_evidence()}

<section class="section white" id="career-experience"><div class="container">
<div class="head"><div><p class="eyebrow">Experience by mandate</p><h2>Where the work took place.</h2></div><p>Selected mandates and contributions across enterprise AI, Data and Analytics. My CV carries the complete career chronology.</p></div>
<div class="grid3 career-mandates-grid">
<article class="card"><span class="org">MSX International · {MSX_PUBLIC_DATES.replace(' - ', ' – ')}</span><span class="career-mandate-location">Göteborg, Sweden</span><h3>AI &amp; Data CoE Director</h3><p>I led the enterprise AI &amp; Data CoE foundation across functions and Value Streams, consolidating 80+ opportunities and owning the assessment, design, development, requirements and implementation work for dozens of leadership-sponsored opportunities. I introduced decision criteria, lifecycle checkpoints, RACI materials, a seven-pillar assessment and a {MSX_ROADMAP.replace('-', '–')} maturity roadmap. Through business managers, engineering leaders and initiative owners, I set common priorities and delivery expectations. Governance, AI literacy and Champions foundations supported investment decisions and distributed delivery ownership.</p></article>
<article class="card"><span class="org">Volvo Group / Volvo Trucks · {VOLVO_CURRENT_DATES.replace(' - ', ' – ')}</span><span class="career-mandate-location">Göteborg, Sweden</span><h3>Data Analytics and AI Leader</h3><p>Led business-facing AI and analytics work across warranty, sales and aftermarket, including Copilot and agent initiatives, requirements and testing for several GenAI prototypes, stakeholder engagement and adoption planning with Digital &amp; IT. I provided functional direction through business managers, engineering leaders and technical teams, coordinating requirements, testing, adoption and delivery priorities. This provided strong exposure to connected-vehicle operations. I also owned technical and business-side responsibilities for Power BI Premium capacity serving more than 4,000 users.</p></article>
<article class="card"><span class="org">Kimberly-Clark · {KIMBERLY_DATES.replace(' - ', ' – ')}</span><span class="career-mandate-location">Kraków, Poland</span><h3>AI Strategist · EMEA</h3><p>Reported to the Chief Data &amp; Analytics Officer, helping manufacturing, supply-chain and commercial teams evaluate AI value, feasibility and readiness across functions.</p></article>
<article class="card"><span class="org">Volvo Group · {VOLVO_SENIOR_AI_DATES.replace(' - ', ' – ')}</span><span class="career-mandate-location">Wrocław, Poland</span><h3>Senior AI Business Expert</h3><p>Led business requirements, product work and cross-functional coordination in an AI &amp; ML CoE, and drove practical AI adoption across international teams. I delivered 100+ practical AI learning sessions at Volvo, communicating with executives, engineers and international teams. Across both Volvo AI roles, I shaped and supported {VOLVO_AI_INITIATIVES} AI initiatives, proofs of concept and projects at different stages of maturity.</p></article>
<article class="card"><span class="org">IBM · Jul 2016 – Jun 2018</span><span class="career-mandate-location">Wrocław, Poland</span><h3>Cloud &amp; AI Project Manager · Watson Solution Designer</h3><p>My AI journey began with IBM Watson in Poland in 2016, building on enterprise infrastructure and cloud solution management. I advised sales teams on cognitive and AI solutions, worked on cloud and AI projects, and applied IBM Design Thinking to frame customer problems and shape solutions around business needs. This experience established a way of working I still use today: understand the problem, translate it into technical possibilities and bring business and technology teams together around a credible solution.</p></article>
</div>
<p class="muted" style="margin-top:20px;max-width:1050px;line-height:1.7"><strong>Technical foundation — and where it still matters.</strong> My career began in hands-on systems administration and senior IT engineering, followed by enterprise infrastructure and cloud services at HPE in Milano, Italy, and IBM in Wrocław, Poland. My AI experience began with IBM Watson in Poland in 2016. I have worked with Azure, AWS and Databricks and engage directly with developers and IT teams on requirements, architecture, testing, delivery trade-offs, data dependencies, feasibility, quality and cost. I have also led GenAI prototype work, including testing multilingual customer-interview analysis and what it would take to operate the solution beyond a demonstration. <a href="?page=about" target="_self">Career background →</a></p>
</div></section>

<section class="section soft" id="leadership-references" data-analytics-section="impact-leadership-references"><div class="container">
<div class="head"><div><p class="eyebrow">Leadership references</p><h2>Comments from people I worked with.</h2></div><p>Published professional recommendations from senior colleagues.</p></div>
<div class="principles">
<article class="principle"><span>Direct manager · Volvo Trucks</span><h3>Claes Sandros</h3><p><strong>Acting Head of Data and Vice President Data, Analytics &amp; AI, Volvo Trucks</strong></p><p style="font:500 18px/1.5 Georgia,serif;color:var(--ink);margin-top:20px">“What truly impressed me was his ability to combine deep analytical knowledge with strategic thinking and a collaborative mindset.”</p><div class="proof"><a href="{CLAES_LINKEDIN}" target="_blank" rel="noopener" data-hq-event="reference_claes_impact">LinkedIn profile ↗</a></div></article>
<article class="principle"><span>Senior cross-functional colleague · Volvo Group</span><h3>Anna Börjesson Sandberg</h3><p><strong>VP, Digital Transformation, Volvo Group Trucks Technology</strong></p><p style="font:500 18px/1.5 Georgia,serif;color:var(--ink);margin-top:20px">“Jair continuously wanted to move towards the future of Data and AI and could always explain the purpose and next possible steps.”</p><div class="proof"><a href="{ANNA_LINKEDIN}" target="_blank" rel="noopener" data-hq-event="reference_anna_impact">LinkedIn profile ↗</a></div></article>
</div>
</div></section>
{portfolio_next_navigation("impact")}
</main>{footer()}'''

from __future__ import annotations

from site_assets import CV_URI, HERO_URI, LINKEDIN
from site_components import nav, footer, CV_DOWNLOAD_NAME
from page_home_featured import home_featured_article
from home_whats_new import home_whats_new
from home_employer_strip import home_employer_strip
from home_pathways import home_pathways
from portfolio_operating_evidence import home_evidence
from career_facts import PROFILE_TECH_YEARS, MSX_PUBLIC_DATES


def home() -> str:
    return f'''{nav("home")}<main>
<section class="hero" data-portfolio-release="operating-evidence-2.0"><div class="container heroin"><div><p class="eyebrow">Enterprise AI · Data · Analytics</p><h1>Jair Ribeiro<span>Enterprise AI &amp; Data Leader</span></h1><p class="deck">I lead enterprise AI and Data work from strategy and portfolio decisions through product development, governance and adoption. At Volvo and MSX, I led through business managers, engineering leaders and multidisciplinary teams, turning strategic priorities into capabilities people can build, own and use.</p><p class="context">Based in Gothenburg, Sweden · {PROFILE_TECH_YEARS} years in enterprise technology</p><div class="actions"><a class="btn primary" href="?page=impact" target="_self" data-hq-event="impact_home">Explore my AI leadership →</a><a class="btn text" href="?page=ai-data-governance" target="_self" data-hq-event="governance_home">AI &amp; Data Governance →</a><a class="btn text" href="?page=cv" target="_self" data-hq-event="cv_choices_home">CV downloads →</a></div></div><div class="portrait"><img src="{HERO_URI}" alt="Jair Ribeiro contributing to an executive AI panel" loading="eager" fetchpriority="high" decoding="async"><div class="note"><span>Operating perspective</span><strong>Working AI needs a business owner, a useful workflow and a team ready to operate it.</strong></div></div></div></section>


{home_employer_strip()}


{home_pathways()}

{home_evidence()}

<section class="section white" id="leadership-scope-summary"><div class="container"><div class="head"><div><p class="eyebrow">Organizational leadership</p><h2>Leading across business and engineering.</h2></div><p>Setting direction through managers and technical leaders, coordinating distributed teams and establishing clear priorities, ownership and delivery expectations.</p></div><a class="btn text" href="?page=impact#leadership-scope" target="_self" data-hq-event="home_leadership_scope">Explore my leadership scope →</a></div></section>

<section class="section soft" id="professional-network-summary" style="scroll-margin-top:6rem"><div class="container"><div class="head"><div><p class="eyebrow">Professional network &amp; community</p><h2>A network built over 18 years.</h2></div><p>Across countries, industries and disciplines, LinkedIn has helped me stay connected to the people shaping business, technology and AI.</p></div>
<div class="grid3">
<article class="card" style="padding:clamp(16px,2vw,24px);min-width:0"><span class="org">First-degree network</span><h3 style="font-size:clamp(1.75rem,3vw,2.5rem);margin:14px 0 8px">30,000</h3><p style="margin-bottom:0">Across industries, at LinkedIn's connection limit.</p></article>
<article class="card" style="padding:clamp(16px,2vw,24px);min-width:0"><span class="org">Leadership breadth</span><h3 style="font-size:clamp(1.75rem,3vw,2.5rem);margin:14px 0 8px">5,430</h3><p style="margin-bottom:0">Directors, Heads and VPs across business functions.</p></article>
<article class="card" style="padding:clamp(16px,2vw,24px);min-width:0"><span class="org">AI, data &amp; analytics</span><h3 style="font-size:clamp(1.75rem,3vw,2.5rem);margin:14px 0 8px">2,549</h3><p style="margin-bottom:0">Specialists in the disciplines behind enterprise AI.</p></article>
<article class="card" style="padding:clamp(16px,2vw,24px);min-width:0"><span class="org">Engineering &amp; technology</span><h3 style="font-size:clamp(1.75rem,3vw,2.5rem);margin:14px 0 8px">3,642</h3><p style="margin-bottom:0">The people who build and operate technology.</p></article>
<article class="card" style="padding:clamp(16px,2vw,24px);min-width:0"><span class="org">Consulting &amp; advisory</span><h3 style="font-size:clamp(1.75rem,3vw,2.5rem);margin:14px 0 8px">2,036</h3><p style="margin-bottom:0">Perspectives on strategy and organizational change.</p></article>
<article class="card" style="padding:clamp(16px,2vw,24px);min-width:0"><span class="org">Building professional relationships</span><h3 style="font-size:clamp(1.75rem,3vw,2.5rem);margin:14px 0 8px">18 years</h3><p style="margin-bottom:0">A network built alongside my international career.</p></article>
</div><p><a class="btn text" href="?page=about#professional-network" target="_self" data-hq-event="network_home_to_about">Explore my professional network →</a></p></div></section>

{home_whats_new()}

{home_featured_article(instant=True)}


<section class="cta"><div class="container ctain"><div><h2>For enterprise AI and Data mandates.</h2><p>Experience leading AI opportunities, testing practical solutions, guiding investment choices and developing people and operating models across international teams.</p></div><div class="actions"><a class="btn ghost" href="?page=contact" target="_self" data-hq-event="contact_home_final">Contact →</a><a class="btn ghost" href="{LINKEDIN}" target="_blank" rel="noopener" data-hq-event="linkedin_home_final">LinkedIn ↗</a></div></div></section>
</main>{footer()}'''

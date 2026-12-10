from __future__ import annotations

from site_assets import CV_URI, HERO_URI, LINKEDIN
from site_media import HOME_STUDIO_URI
from site_components import nav, footer, CV_DOWNLOAD_NAME
from page_home_featured import home_featured_article
from home_whats_new import home_whats_new
from home_employer_strip import home_employer_strip
from home_pathways import home_pathways
from portfolio_operating_evidence import home_evidence
from page_work_value_loop import work_value_feature
from career_facts import PROFILE_TECH_YEARS, MSX_PUBLIC_DATES


# The portrait contains real dark-grey studio pixels, not pure black.
# Fade only its adjoining edge into the black hero, without changing the
# photograph, crop, text, dimensions or foreground note.
_HOME_HERO_BLEND = """
<style>
.site .hero.home-hero,
.site .hero.home-hero>.heroin,
.site .hero.home-hero .home-studio-portrait {
    background:#000;
}
.site .hero.home-hero .home-studio-portrait img {
    background:transparent;
    -webkit-mask-image:linear-gradient(to right,transparent 0%,#000 16%);
    mask-image:linear-gradient(to right,transparent 0%,#000 16%);
    -webkit-mask-repeat:no-repeat;
    mask-repeat:no-repeat;
    -webkit-mask-size:100% 100%;
    mask-size:100% 100%;
}
@media(max-width:700px),(max-device-width:700px){
    .site .hero.home-hero .home-studio-portrait img {
        -webkit-mask-image:linear-gradient(to bottom,transparent 0%,#000 12%);
        mask-image:linear-gradient(to bottom,transparent 0%,#000 12%);
    }
}
</style>
"""


def home() -> str:
    return f'''{nav("home")}{_HOME_HERO_BLEND}<main>
<section class="hero home-hero" style="background:#000" data-portfolio-release="operating-evidence-2.0"><div class="container heroin"><div><p class="eyebrow">Enterprise AI · Data · Analytics</p><h1>Jair Ribeiro<span>Enterprise AI &amp; Data Leader</span></h1><p class="deck">I approach AI and Data leadership from the enterprise perspective, shaped by over two decades in technology and a decade working with AI. My experience spans strategy, investment decisions, product development, governance and adoption. I lead through business managers, engineering leaders and multidisciplinary teams, connecting strategic priorities with the realities of enterprise operations.</p><p class="context">Based in Gothenburg, Sweden · International leadership experience</p><div class="actions"><a class="btn primary" href="?page=impact" target="_self" data-hq-event="impact_home">Explore my AI leadership →</a><a class="btn text" href="?page=ai-data-governance" target="_self" data-hq-event="governance_home">AI &amp; Data Governance →</a><a class="btn text" href="?page=cv" target="_self" data-hq-event="cv_choices_home">View my CV · 3 PDF formats →</a></div></div><div class="portrait home-studio-portrait"><img src="{HOME_STUDIO_URI or HERO_URI}" alt="Jair Ribeiro in a navy suit, studio portrait" loading="eager" fetchpriority="high" decoding="async"><div class="note"><span>Operating perspective</span><strong>AI creates lasting value when business teams can use it, operate it and own the outcome.</strong></div></div></div></section>


{home_employer_strip()}


{home_pathways()}

{home_evidence()}

{work_value_feature('home')}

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

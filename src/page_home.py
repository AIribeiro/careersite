from __future__ import annotations

from site_assets import CV_URI, HERO_URI, LINKEDIN
from site_media import HOME_STUDIO_URI
from site_components import nav, footer, CV_DOWNLOAD_NAME
from page_home_featured import home_featured_article
from home_employer_strip import home_employer_strip
from home_pathways import home_pathways
from portfolio_operating_evidence import home_evidence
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
<section class="hero home-hero" style="background:#000" data-portfolio-release="operating-evidence-2.0"><div class="container heroin"><div><p class="eyebrow">Enterprise AI · Data · Analytics</p><h1>Jair Ribeiro<span>Enterprise AI &amp; Data Leader</span></h1><p class="deck">I lead enterprise AI and Data work with business and technical teams, from deciding what to invest in to shaping requirements and overseeing delivery. I have led the development and testing of AI prototypes, consolidated dozens of AI opportunities into a common assessment process, and owned shared analytics capacity serving more than 4,000 users. My 20+ years in technology include day-to-day decisions about resources, ownership and support.</p><p class="context">Based in Gothenburg, Sweden · International leadership experience</p><div class="actions"><a class="btn primary" href="?page=impact" target="_self" data-hq-event="impact_home">Explore selected work →</a><a class="btn text" href="?page=ai-data-governance" target="_self" data-hq-event="governance_home">AI &amp; Data Governance →</a><a class="btn text" href="?page=cv" target="_self" data-hq-event="cv_choices_home">Contact &amp; download CV →</a></div></div><div class="portrait home-studio-portrait"><img src="{HOME_STUDIO_URI or HERO_URI}" alt="Jair Ribeiro in a navy suit, studio portrait" loading="eager" fetchpriority="high" decoding="async"><div class="note"><span>Operating perspective</span><strong>AI creates lasting value when business teams can use it, operate it and own the outcome.</strong></div></div></div></section>


{home_employer_strip()}


{home_evidence()}

{home_pathways()}




{home_featured_article(instant=True)}


<section class="cta"><div class="container ctain"><div><h2>Discuss an enterprise AI or Data leadership role.</h2><p>For hiring managers and recruiters: explore my experience, download my CV or contact me directly.</p></div><div class="actions"><a class="btn ghost" href="?page=contact" target="_self" data-hq-event="contact_home_final">Contact →</a><a class="btn ghost" href="{LINKEDIN}" target="_blank" rel="noopener" data-hq-event="linkedin_home_final">LinkedIn ↗</a></div></div></section>
</main>{footer()}'''

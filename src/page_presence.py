from __future__ import annotations

from site_components import nav, footer, opportunity
from site_assets import (
    HERO_URI,
    WORKSHOP_URI,
    PANEL_DIALOGUE_URI,
    THINKING_PANEL_URI,
    AI_PANEL_URI,
    CONTACT_URI,
    ABOUT_BW_URI,
)
from site_media import (
    presence_thinkers360,
    presence_global_ambassador,
    presence_ai_learning,
    presence_dfm_2023,
)


DFM_2026_IMAGE = "https://www.digitalfirstmagazine.com/wp-content/uploads/2026/06/Jair-Ribeiro.jpeg"


def _media(uri: str, alt: str, *, contain: bool = False, variant: str = "") -> str:
    if not uri:
        return ""
    classes = ["presence-media"]
    if contain:
        classes.append("contain")
    if variant:
        classes.append(variant)
    return (
        f'<div class="{" ".join(classes)}">'
        f'<img src="{uri}" alt="{alt}" loading="lazy" decoding="async">'
        '</div>'
    )


def presence() -> str:
    return f'''{nav("presence")}<main>
<section class="pagehero"><div class="container"><p class="eyebrow">Speaking &amp; Publications</p><h1>Selected speaking, publications and external contributions.</h1><p>A selected record of externally documented work connected to enterprise AI, data, adoption and governance.</p></div></section>

<section class="section white" id="professional-network"><div class="container"><div class="head"><div><p class="eyebrow">Professional network &amp; industry influence</p><h2>18 years of connections across business, technology and AI.</h2></div><p>My international career has brought me into contact with executives, practitioners, researchers, advisors and people building the next generation of enterprise technology. LinkedIn has become a place to keep those perspectives in conversation.</p></div>
<div class="grid3">
<article class="card"><span class="org">First-degree network</span><h3 style="font-size:clamp(2rem,4vw,3rem)">30,000</h3><p>Connection records in my November 2026 LinkedIn export — the platform's first-degree connection limit.</p></article>
<article class="card"><span class="org">Leadership breadth</span><h3 style="font-size:clamp(2rem,4vw,3rem)">8,900+</h3><p>Records with titles containing director, head, vice president, chief, president, founder, owner or managing partner terms, counted once per record.</p></article>
<article class="card"><span class="org">AI, data &amp; analytics</span><h3 style="font-size:clamp(2rem,4vw,3rem)">2,500+</h3><p>Connection records with AI, machine learning, data, analytics or business intelligence terms in their professional titles.</p></article>
</div>
<div class="head" style="margin-top:2rem"><div><p class="eyebrow">A cross-functional professional community</p><h2>Different perspectives on the same enterprise questions.</h2></div><p>AI leadership draws on technical expertise, business decisions and the ability to work across organizational boundaries. The composition of my network reflects that breadth.</p></div>
<div class="grid3">
<article class="card"><span class="org">Engineering &amp; technology</span><h3>3,600+</h3><p>Technical and engineering title matches.</p></article>
<article class="card"><span class="org">Consulting &amp; advisory</span><h3>2,000+</h3><p>Consulting and advisory title matches.</p></article>
<article class="card"><span class="org">Talent &amp; recruitment</span><h3>1,900+</h3><p>Recruitment, talent acquisition and executive-search title matches.</p></article>
</div>
<div class="twocol" style="margin-top:2rem"><div><h3>What I value about this network</h3><p>It gives me a way to exchange perspectives across industries, stay connected to the people doing the work and bring business and technology questions into the same conversation. The next chapter is about making those conversations more useful, not just increasing the number.</p></div><div><h3>About these figures</h3><p class="muted">Source: my LinkedIn connection export, November 2026; connection dates 17 November 2008–26 November 2026. Figures are rounded title-keyword counts; professional categories overlap, and exported titles are not verified current roles. They are not follower demographics, engagement measures, endorsements or evidence of individual relationships. Only broad aggregates are published; no individual contact details or correspondence are disclosed.</p><p><a href="https://www.linkedin.com/help/linkedin/answer/a567364" target="_blank" rel="noopener">LinkedIn's connection limit ↗</a></p></div></div>
</div></section>

<section class="section white"><div class="container"><div class="head"><div><p class="eyebrow">Selected speaking</p><h2>Enterprise AI, adoption, governance and the operating questions around scale.</h2></div><p>The emphasis is on externally verifiable engagements where the subject connects directly to the leadership work represented elsewhere in this portfolio.</p></div>
<div class="grid3">
<article class="card presence-card">{_media(HERO_URI, "Jair Ribeiro speaking at SMAU")}<div class="presence-body"><span class="org">SMAU Stockholm · 2026</span><h3>Driving Transformation through AI and Digitalisation</h3><p>Panel discussion with Microsoft, Politecnico di Milano and SSE Business Lab on how AI and digitalisation are shaping business ecosystems and practical use cases.</p><p><a href="https://www.smau.it/stockholm/schedule/driving-transformation-through-ai-and-digitalisation" target="_blank" rel="noopener" data-hq-event="article_presence_smau_stockholm">Official event record ↗</a></p></div></article>
<article class="card presence-card">{_media(AI_PANEL_URI, "Jair Ribeiro in an industry discussion at SMAU")}<div class="presence-body"><span class="org">SMAU Milano · 2025</span><h3>Digitalization &amp; Innovation: Powering the Future of Smart Cities</h3><p>Round-table discussion on AI, data, mobility and human-centered digitalisation, in collaboration with the Italian Trade Agency.</p><p><a href="https://www.smau.it/milano/2025/programma/digitalization-innovation-powering-the-future-of-smart-cities" target="_blank" rel="noopener" data-hq-event="article_presence_smau_milan">Official event record ↗</a></p></div></article>
<article class="card presence-card">{_media(CONTACT_URI, "Jair Ribeiro speaking at an AI leadership event")}<div class="presence-body"><span class="org">Chief AI Officer Exchange Europe · 2024</span><h3>Getting the Business on Board</h3><p>Keynote on connecting people and AI through storytelling, AI literacy and cross-functional adoption. Also contributed to the event's discussion on AI ownership and accountability.</p><p><a href="https://eco-cdn.iqpc.com/eco/files/event_content/chief-ai-officcer-exchange-europe-event-agenda-2024SUq6T8hBKVXfnBqCHm3LLUYAgsH9fL5OPo5cKlEK.pdf" target="_blank" rel="noopener" data-hq-event="article_presence_caio">Official agenda ↗</a></p></div></article>
<article class="card presence-card">{_media(THINKING_PANEL_URI, "Jair Ribeiro on stage at an AI conference")}<div class="presence-body"><span class="org">GAIA Conference · Gothenburg · 2024</span><h3>Ethics, law and responsible AI</h3><p>Panel contribution at Gothenburg's applied AI and data conference, alongside participants from academia, industry and the public sphere.</p><p><a href="https://www.gaia.fish/2024" target="_blank" rel="noopener" data-hq-event="article_presence_gaia">Conference record ↗</a></p></div></article>
<article class="card presence-card">{_media(WORKSHOP_URI, "Jair Ribeiro addressing an enterprise AI audience")}<div class="presence-body"><span class="org">Generative AI Summit · London · 2024</span><h3>Enterprise Generative AI</h3><p>Speaker at the second annual summit focused on moving Generative AI from initial trials toward enterprise use and operational value.</p><p><a href="https://aiml.events/events/generative-ai-summit-2024" target="_blank" rel="noopener" data-hq-event="article_presence_genai">Event record ↗</a></p></div></article>
<article class="card presence-card">{_media(PANEL_DIALOGUE_URI, "Jair Ribeiro on the Financial Times Future of AI Summit stage")}<div class="presence-body"><span class="org">Financial Times Future of AI Summit · 2023</span><h3>Infusing AI into the business</h3><p>Panel discussion moderated by the Financial Times on how organizations move AI beyond specialist teams and into business operations.</p><p><a href="https://www.edreamsodigeo.com/press-releases/2023/11/edreams-odigeo-shares-insights-on-infusing-ai-into-business-operations-at-the-financial-times-future-of-ai-summit/" target="_blank" rel="noopener" data-hq-event="article_presence_ft">Independent event coverage ↗</a></p></div></article>
</div></div></section>

<section class="section soft presence-evidence-section" id="presence-publications"><div class="container"><div class="head"><div><p class="eyebrow">Selected publications &amp; media</p><h2>Writing that stays close to enterprise choices.</h2></div><p>The strongest pieces connect technology with governance, data, work, adoption and management responsibility rather than treating AI as a technology trend in isolation.</p></div>
<div class="grid3 presence-evidence-grid">
<article class="card presence-card">{_media(DFM_2026_IMAGE, "Digital First Magazine feature with Jair Ribeiro", contain=True)}<div class="presence-body"><span class="org">Digital First Magazine · 2026</span><h3>AI Governance Is Not About Control. It Is About Scale.</h3><p>Expert opinion on governance as an operating capability for ownership, trust and repeatable enterprise use.</p><p><a href="https://www.digitalfirstmagazine.com/leaders-are-finally-understanding-ai-governance-is-not-about-control-it-is-about-scale-temp/" target="_blank" rel="noopener" data-hq-event="article_presence_dfm_2026">Read publication ↗</a></p></div></article>
<article class="card presence-card">{_media(presence_dfm_2023, "Digital First Magazine June 2023 cover featuring Jair Ribeiro", contain=True, variant="portrait-cover")}<div class="presence-body"><span class="org">Digital First Magazine · 2023</span><h3>Navigating the Ethical AI Landscape</h3><p>Cover story in the magazine's June 2023 issue on responsible AI and the leadership responsibility around ethical development and use.</p><p><a href="https://www.digitalfirstmagazine.com/june-2023-10-must-watch-innovators-to-follow-in-2023/" target="_blank" rel="noopener" data-hq-event="article_presence_dfm_2023">Issue record ↗</a></p></div></article>
<article class="card presence-card">{_media(ABOUT_BW_URI, "Jair Ribeiro, featured by CIO Applications Europe")}<div class="presence-body"><span class="org">CIO Applications Europe</span><h3>Transforming the Trucking Industry with Data Analytics and AI</h3><p>Interview on data quality, data culture, Generative AI and the practical conditions required to use analytics effectively in a large enterprise.</p><p><a href="https://www.cioapplicationseurope.com/cxoinsights/transforming-the-trucking-industry-with-data-analytics-and-ai-nid-3643.html" target="_blank" rel="noopener" data-hq-event="article_presence_cio_trucking">Read interview ↗</a></p></div></article>
</div></div></section>

<section class="section white"><div class="container twocol"><div><p class="eyebrow">Books &amp; longer-form work</p><h2>Long-form writing as a way to develop and test a point of view.</h2><p class="muted">Books and longer essays have been a secondary part of my professional work, not a separate career identity. The common thread is making technical and organizational questions understandable enough for leaders, practitioners and wider audiences to discuss them seriously.</p></div><div><div class="timeline">
<div class="trow"><b>2025</b><div><strong>The Last Human Question</strong><span>How Leaders and Workers Can Protect Human Roles in an AI-Driven European Job Market. Published through Amazon KDP; independently indexed by Google Books.</span><span><a href="https://books.google.com/books/about/The_Last_Human_Question.html?id=ZfG40QEACAAJ" target="_blank" rel="noopener" data-hq-event="article_presence_last_human">Google Books ↗</a></span></div></div>
<div class="trow"><b>2021</b><div><strong>AI, Robotics and Coding (for Parents)</strong><span>An accessible guide to AI, robotics and coding for parents thinking about children's skills, technology and ethical awareness.</span><span><a href="https://www.goodreads.com/book/show/57115956-ai-robotics-and-coding" target="_blank" rel="noopener" data-hq-event="article_presence_parents_book">Book record ↗</a></span></div></div>
<div class="trow"><b>2021</b><div><strong>A.I. in 2020: A Year Writing about Artificial Intelligence</strong><span>A collection of explanatory essays on AI concepts written for a broad audience.</span><span><a href="https://www.thinkers360.com/tl/jairribeiro" target="_blank" rel="noopener" data-hq-event="article_presence_ai2020">Publication record ↗</a></span></div></div>
</div></div></div></section>

<section class="section soft presence-evidence-section" id="presence-recognition"><div class="container"><div class="head"><div><p class="eyebrow">External recognition</p><h2>Selected third-party recognition and networks.</h2></div><p>Only externally documented items are included here.</p></div><div class="grid3 presence-evidence-grid">
<article class="card presence-card">{_media(presence_thinkers360, "Thinkers360 Top 50 Global Thought Leaders and Influencers on AI, June 2021", contain=True)}<div class="presence-body"><span class="org">Thinkers360 · 2021</span><h3>Top 50 Global Thought Leaders and Influencers on AI</h3><p>Included in Thinkers360's June 2021 global AI leaderboard while working at Volvo Group.</p><p><a href="https://www.thinkers360.com/top-50-global-thought-leaders-and-influencers-on-ai-june-2021/" target="_blank" rel="noopener" data-hq-event="article_presence_thinkers360">Source ↗</a></p></div></article>
<article class="card presence-card">{_media(presence_global_ambassador, "Global AI Ambassador recognition for Jair Ribeiro", variant="ambassador-focus")}<div class="presence-body"><span class="org">SwissCognitive</span><h3>Global AI Ambassador</h3><p>Member of SwissCognitive's international ambassador network, with a focus on responsible, human-centered AI discussion.</p><p><a href="https://swisscognitive.com/ambassadors/jair-ribeiro" target="_blank" rel="noopener" data-hq-event="article_presence_swisscognitive">Profile ↗</a></p></div></article>
<article class="card presence-card">{_media(presence_ai_learning, "Jair Ribeiro with participants after an AI learning session")}<div class="presence-body"><span class="org">Enterprise learning</span><h3>100+ AI learning sessions at Volvo Group</h3><p>I delivered more than 100 practical AI learning sessions at Volvo, explaining capabilities and limitations to business teams and technical colleagues. The sessions supported international adoption efforts; later, at MSX, I developed literacy and Champions foundations to build local skills and ownership.</p></div></article>
</div></div></section>

<section class="section white"><div class="container"><div class="head"><div><p class="eyebrow">Earlier appearances</p><h2>Selected archive.</h2></div><p>Earlier speaking and event records showing continuity in business-facing AI communication.</p></div><div class="timeline">
<div class="trow"><b>2022</b><div><strong>IT Manager of Tomorrow</strong><span>Navigating career and skill development in the era of AI · Kimberly-Clark.</span><span><a href="https://www.tlt-summit.com/edition/2022" target="_blank" rel="noopener" data-hq-event="article_presence_itmt">Event archive ↗</a></span></div></div>
<div class="trow"><b>2019</b><div><strong>Codiax · Cluj-Napoca</strong><span>How to create a successful Artificial Intelligence strategy in business · Volvo Group.</span><span><a href="https://www.iqads.ro/articol/48601/codiax-2019-deep-tech-fueling-innovation" target="_blank" rel="noopener" data-hq-event="article_presence_codiax">Event coverage ↗</a></span></div></div>
<div class="trow"><b>2019</b><div><strong>TechFika · Wrocław</strong><span>Autonomous Vehicles — what's the technology behind them?</span><span><a href="https://crossweb.pl/wydarzenia/techfika-vol-3/" target="_blank" rel="noopener" data-hq-event="article_presence_techfika">Event archive ↗</a></span></div></div>
</div></div></section>
</main>{footer()}'''

"""Public executive handbook series. No member session or CMS dependency."""
from html import escape
from site_components import nav, footer

PDF = "The_State_of_AI_in_Swedish_Manufacturing_and_Automotive_2027.pdf"
RETAIL = "The_State_of_AI_in_Retail_and_Consumer_Business_2027.pdf"
RETAIL_SAMPLES = (
    (5, "What the surveys show", "How common is AI among online retailers, and where does the survey evidence end?"),
    (14, "From forecast to shelf", "Why two stores can waste less food for very different reasons."),
    (21, "An enterprise AI perspective", "What commercial vehicle analytics taught me about the distance between a prediction and a customer outcome."),
)
FINANCE = "The_State_of_AI_in_Banking_Finance_and_Insurance_2027.pdf"
FINANCE_SAMPLES = (
    (7, "Swedish AI adoption", "The supervisory evidence on adoption, where organisations are using AI and the limits of the national baseline."),
    (20, "Securities and investment services", "What European supervisory research reveals about AI across the wider financial market."),
    (26, "AI and market stability", "What common dependencies, market concentration and the evidence mean for financial services."),
    (34, "My view of 2027", "The developments I expect to matter and the evidence that would change my assessment."),
)
SERVICES = "The_State_of_AI_in_Professional_and_Business_Services_2027.pdf"
SERVICES_SAMPLES = (
    (2, "A note from Jair Ribeiro", "The author’s leadership perspective on the research and what changes for the client."),
    (11, "Swedish adoption by technique", "See which kinds of AI appear most often in Swedish consulting firms and how precise the estimates are."),
    (42, "The economics of expertise", "Explore how pricing, capacity and the cost of review can affect the economics of professional services."),
    (48, "My leadership perspective", "My view of what practice leaders can do with the evidence, including investment choices, expertise and client value."),
)
PUBLIC_SERVICES = "The_State_of_AI_in_Public_Services_and_Healthcare_December_2026.pdf"
PUBLIC_SERVICES_SAMPLES = (
    (2, "A leadership perspective", "My experience in enterprise AI and data leadership, and why public services demand a different test of value."),
    (10, "Equal access to services", "What Sweden’s 2026 internet-use figures reveal about the need to keep accessible alternatives."),
    (12, "Capacity and clinical safety", "What the Swedish MASAI trial measured, including reading workload and clinical outcomes."),
    (18, "When an AI system is withdrawn", "A Swedish regulatory case that shows why monitoring, correction and decision responsibility matter."),
)
SAMPLES = (
    (13, "Evidence of industrial adoption", "Understand where AI is demonstrating practical value in Swedish industry and where the evidence remains uncertain."),
    (29, "Industrial AI and business value", "Explore the economic potential of industrial AI and the conditions needed for lasting value across operations."),
    (43, "Leadership and accountability", "Consider how evidence, investment priorities and clear responsibilities support informed leadership decisions."),
)


def download(event, filename=PDF):
    slug, number = {PDF: ("manufacturing", "01"), RETAIL: ("retail", "02"),
                    FINANCE: ("finance", "03"), SERVICES: ("services", "04"), PUBLIC_SERVICES: ("public-services", "05")}[filename]
    suffix = {"services": "?dec2026", "retail": "?dec2026", "finance": "?dec2026"}.get(slug, "")
    preview = f"handbook-{slug}-preview.pdf"
    preview_pages = 7 if slug == "public-services" else 5
    return (
        f'<div class="hb-actions" aria-label="Volume {number} download options">'
        f'<a class="hb-action hb-preview" href="app/static/{preview}{suffix}" download="{preview}" '
        f'target="_blank" rel="noopener" data-hq-event="handbooks_preview_{event}">Free preview PDF <span aria-hidden="true">↓</span></a>'
        f'<a class="hb-action" href="?page=readers&amp;handbook={slug}" target="_self" '
        f'data-hq-event="handbooks_full_access_{event}">Get full handbook <span aria-hidden="true">→</span></a>'
        f'</div><p class="hb-access-note">Preview: {preview_pages} pages, no account needed. Full PDF: free verified reader account.</p>'
    )


def handbooks() -> str:
    samples = "".join(
        f'<figure><a href="app/static/handbook-{num}.jpg" target="_blank" rel="noopener" '
        f'aria-label="Enlarge page {num} in a new tab"><img loading="lazy" width="864" height="1221" '
        f'src="app/static/handbook-{num}.jpg" alt="{title}, page {num}"><span>Page {num} ↗</span></a>'
        f'<figcaption><h3>{title}</h3><p>{summary}</p></figcaption></figure>'
        for num, title, summary in SAMPLES
    )
    retail_samples = "".join(
        f'<figure><a href="app/static/retail-{num}.jpg" target="_blank" rel="noopener" '
        f'aria-label="Enlarge page {num} in a new tab"><img loading="lazy" width="864" height="1221" '
        f'src="app/static/retail-{num}.jpg" alt="{title}, page {num}"><span>Page {num} ↗</span></a>'
        f'<figcaption><h3>{title}</h3><p>{summary}</p></figcaption></figure>'
        for num, title, summary in RETAIL_SAMPLES
    )
    finance_samples = "".join(
        f'<figure><a href="app/static/finance-dec2026-{num}.jpg" target="_blank" rel="noopener" '
        f'aria-label="Enlarge page {num} in a new tab"><img loading="lazy" width="864" height="1221" '
        f'src="app/static/finance-dec2026-{num}.jpg" alt="{title}, page {num}"><span>Page {num} ↗</span></a>'
        f'<figcaption><h3>{title}</h3><p>{summary}</p></figcaption></figure>'
        for num, title, summary in FINANCE_SAMPLES
    )
    services_samples = "".join(
        f'<figure><a href="app/static/services-dec2026-{num}.jpg" target="_blank" rel="noopener" '
        f'aria-label="Enlarge page {num} in a new tab"><img loading="lazy" width="864" height="1221" '
        f'src="app/static/services-dec2026-{num}.jpg" alt="{title}, page {num}"><span>Page {num} ↗</span></a>'
        f'<figcaption><h3>{title}</h3><p>{summary}</p></figcaption></figure>'
        for num, title, summary in SERVICES_SAMPLES
    )
    public_services_samples = "".join(
        f'<figure><a href="app/static/public-services-dec2026-{num}.jpg" target="_blank" rel="noopener" '
        f'aria-label="Enlarge page {num} in a new tab"><img loading="lazy" width="864" height="1221" '
        f'src="app/static/public-services-dec2026-{num}.jpg" alt="{title}, page {num}"><span>Page {num} ↗</span></a>'
        f'<figcaption><h3>{title}</h3><p>{summary}</p></figcaption></figure>'
        for num, title, summary in PUBLIC_SERVICES_SAMPLES
    )
    return STYLE + nav("handbooks") + f"""
<main id="hb" aria-labelledby="hb-title">
<section class="hb-hero" id="handbook-manufacturing" data-analytics-section="handbooks-series">
<div class="hb-wrap hb-grid"><div>
<div class="hb-label">2027 Executive Handbooks &nbsp; / &nbsp; Jair Ribeiro</div>
<h1 id="hb-title">The State of AI<br>in Sweden</h1>
<p class="hb-intro">How is AI being used across Swedish business and public services today? Each handbook examines the published evidence in a different sector, distinguishes what is known from what remains uncertain, and offers my enterprise AI leadership perspective on the developments to watch in 2027.</p><p class="hb-access-note">Download the free previews below. A verified reader account unlocks all complete editions.</p><div class="hb-actions"><a class="hb-action" href="#handbook-public-services" data-hq-event="handbooks_public-services_highlight">New · Explore Volume 05 — Public Services &amp; Healthcare ↓</a></div>
<div class="hb-now"><div class="hb-label">Volume 01 &nbsp; / &nbsp; Available now</div>
<h2>Manufacturing &amp; Automotive</h2>
<p>Explore how Swedish manufacturers are adopting AI, what the evidence reveals about operational and business value, and what it takes to scale beyond individual sites.</p>
{download("manufacturing")}
<p class="hb-meta">48 pages · English · 9.7 MB · Full edition</p></div>
</div><div class="hb-cover"><img src="app/static/handbook-1.jpg" width="864" height="1221" fetchpriority="high" alt="Volume 01 cover showing a passenger car assembly line"></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-samples">
<div class="hb-label">Inside volume 01</div><h2>From industrial adoption to lasting value</h2>
<p class="hb-lede">The handbook examines AI in manufacturing and automotive operations, the strength of the available evidence, and the business and organisational conditions that shape successful adoption. Selected pages offer a closer look at its research.</p>
<div class="hb-samples">{samples}</div>
<div class="hb-note"><strong>Research and scope</strong><p>The 2027 edition draws on 31 sources reviewed through 18 December 2026, including Statistics Sweden, Eurostat and Swedish industrial research. I distinguish company accounts and research aims from measured results. The financial examples are illustrative.</p></div></section>
<section class="hb-hero" id="handbook-retail"><div class="hb-wrap hb-grid"><div><div class="hb-now"><div class="hb-label">Volume 02 &nbsp; / &nbsp; Available now</div>
<h2>Retail &amp; Consumer Business</h2>
<p>Where are Swedish retailers using AI today? Follow the evidence from grocery forecasts and fashion returns to the choices shoppers are willing to delegate.</p>
{download("retail_hero", RETAIL)}
<p class="hb-meta">December 2026 · 29 pages · English · 0.7 MB</p></div>
</div><div class="hb-cover"><img src="app/static/retail-1.jpg?dec2026" width="864" height="1221" loading="lazy" alt="The State of AI in Retail and Consumer Business, Volume 02"></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-retail">
<div class="hb-label">Inside Volume 02 &nbsp; / &nbsp; Commercial AI</div>
<h2>What changes for the shopper?</h2>
<p class="hb-lede">Swedish surveys and company reports tell different parts of the story. The handbook examines how those findings fit together, then closes with Jair Ribeiro’s perspective on leading AI across industries.</p>
<div class="hb-samples">{retail_samples}</div>
<div class="hb-note"><strong>December 2026</strong><p>29 public sources. The research distinguishes Swedish findings from international group results and separates pilots from reported outcomes.</p></div></section>
<section class="hb-hero" id="handbook-finance"><div class="hb-wrap hb-grid"><div><div class="hb-now"><div class="hb-label">Volume 03 &nbsp; / &nbsp; December 2026</div>
<h2>Banking, Finance &amp; Insurance</h2>
<p>How are Swedish banks, insurers, payment providers and investment firms using AI today? This handbook examines the published evidence, considers what it means for the sector and offers my enterprise AI leadership perspective on the developments to watch in 2027.</p>
{download("finance_hero", FINANCE)}
<p class="hb-meta">41 pages · English · 0.39 MB · December 2026</p></div>
</div><div class="hb-cover"><img src="app/static/finance-dec2026-1.jpg" width="864" height="1221" loading="lazy" alt="Volume 03, Banking, Finance and Insurance. Financial services professionals discussing work in a Nordic office."></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-finance">
<div class="hb-label">Inside Volume 03 &nbsp; / &nbsp; The state of AI</div>
<h2>The state of AI across financial services</h2>
<p class="hb-lede">Swedish and European supervisory research, independent studies and nine company examples establish the current picture. The analysis considers what this evidence means for financial services. The final chapters give my enterprise AI leadership perspective and outlook for 2027.</p>
<div class="hb-samples hb-services-samples">{finance_samples}</div>
<div class="hb-note"><strong>December 2026</strong><p>36 linked public references. The handbook distinguishes Swedish adoption statistics, European supervisory findings, company disclosures and independent studies before presenting the sector analysis and my own outlook.</p></div></section>
<section class="hb-hero" id="handbook-services"><div class="hb-wrap hb-grid"><div><div class="hb-now"><div class="hb-label">December 2026 edition &nbsp; / &nbsp; Volume 04</div>
<h2>Professional &amp; Business Services</h2>
<p>Where are Swedish professional firms using AI today? Explore the published evidence across consulting, law, tax, accounting, audit and managed services, followed by analysis of professional work, pricing and client value.</p>
{download("services_hero", SERVICES)}
<p class="hb-meta">57 pages · English · 0.70 MB · Full PDF</p></div>
</div><div class="hb-cover"><img src="app/static/services-dec2026-1.jpg" width="864" height="1221" loading="lazy" alt="Volume 04, Professional and Business Services. Teams working in a Nordic office at dusk."></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-services">
<div class="hb-label">Inside Volume 04 &nbsp; / &nbsp; The economics of expertise</div>
<h2>Where AI is changing professional work</h2>
<p class="hb-lede">The handbook begins with Swedish adoption data and international research, examines how professional services are changing, and closes with my enterprise AI leadership perspective on the decisions firms face. The practical comparison and worksheets help readers apply the findings.</p>
<div class="hb-samples hb-services-samples">{services_samples}</div>
<div class="hb-note"><strong>December 2026 edition</strong><p>30 linked references, with an evidence cutoff of 19 December 2026. Swedish estimates remain distinct from international studies, company disclosures and the author’s interpretation. The investment comparison is illustrative.</p></div></section>
<section class="hb-hero" id="handbook-public-services"><div class="hb-wrap hb-grid"><div><div class="hb-now"><div class="hb-label">Latest edition &nbsp; / &nbsp; Volume 05 &nbsp; / &nbsp; December 2026</div>
<h2>Public Services &amp; Healthcare</h2>
<p>How can Swedish public organisations use AI to improve services while preserving fairness, professional responsibility and public trust? Examine clinical research, public administration and municipal experience to understand where AI can release capacity — and what must remain under professional control.</p>
{download("public_services_hero", PUBLIC_SERVICES)}
<p class="hb-meta">39 pages · English · 0.79 MB · December 2026</p></div>
</div><div class="hb-cover"><img src="app/static/public-services-dec2026-1.jpg" width="864" height="1221" loading="lazy" alt="Volume 05, Public Services and Healthcare. Swedish public-service and healthcare building at dusk."></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-public-services">
<div class="hb-label">Inside Volume 05 &nbsp; / &nbsp; Public value and responsibility</div>
<h2>Better services, with responsibility intact</h2>
<p class="hb-lede">From the MASAI mammography trial to municipal documentation, public access and oversight of individual decisions, this edition distinguishes measured outcomes from reported experience and policy ambitions. It offers practical management tools for evaluating public value, designing human oversight and procuring AI responsibly.</p>
<div class="hb-samples hb-services-samples">{public_services_samples}</div>
<div class="hb-note"><strong>Research and scope</strong><p>39 linked sources reviewed through 19 December 2026, including Digg, SKR, Socialstyrelsen, IMY, SCB, Riksrevisionen, regional reports and peer-reviewed Swedish clinical research. The complete handbook includes a public-value scorecard, staged action plan and three fillable decision tools. These are management aids, not legal or clinical advice.</p></div></section>
<section class="hb-wrap hb-section hb-author"><div><div class="hb-label">A note from Jair Ribeiro</div>
<h2>Why I’m writing these handbooks</h2>
<p>My career has taken me from IT infrastructure in Italy and IBM Watson in Poland to shaping AI strategy across Europe and leading enterprise AI and data teams. Along the way, I’ve worked with people in technology, consumer goods, manufacturing and services. I keep coming back to the same question. Why does an idea that works well in one organisation struggle to find a place in another?</p>
<p>Living in Sweden, I’m curious about what we can learn by looking across sectors. In these handbooks, I bring together what organisations are doing with AI today, what their experiences can teach us and my own view of what to watch in 2027.</p>
<a class="hb-link" href="?page=about" target="_self">About Jair Ribeiro →</a></div>
<div class="hb-end"><div class="hb-label">Latest volume &nbsp; / &nbsp; 05</div><h3>Public Services &amp; Healthcare</h3>{download("public_services_end", PUBLIC_SERVICES)}</div></section>
</main>""" + footer()


STYLE = """<style>
#hb{background:#fcfbf7;color:#102831;font:normal 17px/1.6 Inter,system-ui,sans-serif;overflow-wrap:anywhere}
#hb *{box-sizing:border-box}
#hb .hb-wrap{width:min(1160px,90%);margin:auto}
#hb .hb-section{padding:clamp(44px,6vw,88px) 0}
#hb :is(h1,h2,h3,p,figure){margin:0;padding:0;color:inherit;max-width:none;letter-spacing:normal}
#hb :is(h1,h2,h3){font-family:inherit;line-height:1.09;letter-spacing:-.037em;font-weight:720;text-wrap:balance}
#hb h1{font-size:clamp(46px,6.1vw,86px);margin:18px 0 24px}
#hb h2{font-size:clamp(32px,3.8vw,52px);margin:14px 0 20px}
#hb h3{font-size:clamp(23px,2.1vw,30px);margin:20px 0 12px}
#hb p{font-size:1em;line-height:1.6}
#hb .hb-label,#hb .hb-id small{font:700 12px/1.5 system-ui,sans-serif;letter-spacing:.115em;text-transform:uppercase;color:#006961}
#hb .hb-hero{background:radial-gradient(ellipse at 85% 40%,#214949,transparent 52%),#102831;color:#faf9f4}
#hb .hb-hero .hb-label{color:#8ce4d0}
#hb .hb-grid,#hb .hb-author{display:grid;grid-template-columns:1.35fr 1fr;gap:7%;align-items:center}
#hb .hb-grid{padding:clamp(45px,6vw,86px) 0}
#hb .hb-intro,#hb .hb-lede{font-size:clamp(17px,1.5vw,20px);max-width:780px}
#hb .hb-now{margin-top:30px;border-top:1px solid #4a7171;padding-top:24px}
#hb .hb-now h2{font-size:clamp(26px,2.5vw,35px);margin:10px 0}
#hb .hb-meta{font-size:14px;margin-top:12px;color:#d0dfdc}
#hb .hb-cover{width:88%;max-width:410px;justify-self:center;transform:rotate(3deg);border:1px solid #6d8a8b;box-shadow:-5px 4px #bacbc5,-8px 7px #718c8a,0 30px 45px #04171a99}
#hb img{display:block;width:100%;height:auto;border-radius:0}
#hb a.hb-action{display:inline-flex;align-items:center;justify-content:center;gap:16px;background:#95ebd6;color:#102831;font:700 16px/1.4 system-ui,sans-serif;padding:15px 22px;margin-top:21px;border-radius:6px;text-decoration:none}
#hb .hb-actions{display:flex;flex-wrap:wrap;gap:12px;align-items:stretch;margin-top:18px}
#hb .hb-actions a.hb-action{margin-top:0;font-size:14px;padding:13px 15px;min-height:44px}
#hb .hb-actions a.hb-preview{background:transparent;color:#b8f1e2;border:1px solid #95ebd6}
#hb .hb-actions a.hb-preview:hover{background:#234950;color:#fff}
#hb .hb-access-note{font-size:13px;color:#d0dfdc;line-height:1.55;margin-top:12px}
#hb a.hb-action:hover{background:#c1faed}
#hb a:focus-visible{outline:3px solid #e89754;outline-offset:5px}
#hb .hb-samples,#hb .hb-volumes{display:grid;gap:26px;margin-top:38px;grid-template-columns:repeat(3,minmax(0,1fr))}
#hb .hb-services-samples{grid-template-columns:repeat(4,minmax(0,1fr));gap:22px}
@media(min-width:801px) and (max-width:1100px){
  #hb .hb-services-samples{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media(max-width:800px){
  #hb .hb-services-samples{grid-template-columns:1fr}
}
#hb figure a{display:block;position:relative;background:#e2ece9;padding:26px 15% 34px}
#hb figure img{box-shadow:0 10px 19px #10283126}
#hb figure a:hover img{outline:2px solid #006961}
#hb figure span{position:absolute;bottom:12px;right:12px;font:600 13px system-ui;background:#102831;color:white;padding:7px 12px}
#hb .hb-note{margin-top:38px;padding:22px 26px;background:#edf3f0;border-left:4px solid #006961;font-size:15px}
#hb .hb-plan{background:#f1ede5}
#hb .hb-volumes{grid-template-columns:repeat(2,minmax(0,1fr))}
#hb .hb-future{background:#fffefa;padding:clamp(22px,3vw,42px);border-top:5px solid var(--volume)}
#hb .hb-id{display:flex;align-items:center;justify-content:space-between;color:var(--volume)}
#hb .hb-id span{font:normal 42px/1 Georgia,serif}
#hb .hb-id small{color:inherit}
#hb .hb-future strong{display:block;font:normal 21px/1.4 Georgia,serif;margin:18px 0 13px;color:var(--volume)}
#hb .hb-link{display:inline-block;color:#006961;font-weight:700;margin-top:20px;text-decoration:underline}
#hb .hb-end{background:#102831;color:white;padding:clamp(24px,3vw,42px)}
#hb .hb-end .hb-label{color:#91e7cf}
@media(max-width:800px){
#hb .hb-grid,#hb .hb-author,#hb .hb-volumes,#hb .hb-samples{grid-template-columns:1fr;gap:30px}
#hb .hb-cover{width:65%;max-width:290px;transform:none}
#hb figure{display:grid;grid-template-columns:36% 1fr;gap:18px;align-items:center}
#hb figure a{padding:7px 7px 24px}
#hb figure span{bottom:0;right:0;font-size:11px}
#hb figure h3{margin-top:0;font-size:21px}
#hb figure p{font-size:15px}
#hb .hb-section{padding:44px 0}}
</style>"""

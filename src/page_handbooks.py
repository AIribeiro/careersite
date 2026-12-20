"""Public executive handbook series. No member session or CMS dependency."""
from html import escape
from site_components import nav, footer
from thinking_handbooks import SERIES_EDITION
from handbook_release import handbooks_available, RELEASE_LABEL, RELEASE_CTA
from handbook_preview_delivery import preview_href

PDF = "The_State_of_AI_in_Swedish_Manufacturing_and_Automotive_2027.pdf"
RETAIL = "The_State_of_AI_in_Retail_and_Consumer_Business_2027.pdf"
RETAIL_SAMPLES = (
    (5, "What the surveys show", "How common is AI among online retailers, and where does the survey evidence end?"),
    (14, "From forecast to shelf", "Why two stores can waste less food for very different reasons."),
    (21, "An enterprise AI perspective", "What commercial vehicle analytics taught me about the distance between a prediction and a customer outcome."),
)
FINANCE = "The_State_of_AI_in_Banking_Finance_and_Insurance_2027.pdf"
FINANCE_SAMPLES = (
    (7, "Swedish AI adoption", "What Sweden’s financial regulator asked firms about employee use and systems in production."),
    (20, "Securities and investment services", "What European supervisory research reveals about AI across the wider financial market."),
    (26, "AI and market stability", "What happens when firms use similar models?"),
    (34, "My view of 2027", "The developments I expect to matter and the evidence that would change my assessment."),
)
SERVICES = "The_State_of_AI_in_Professional_and_Business_Services_2027.pdf"
SERVICES_SAMPLES = (
    (2, "A note from Jair Ribeiro", "Why I start with what the client can see."),
    (11, "Swedish adoption by technique", "See which kinds of AI appear most often in Swedish consulting firms and how precise the estimates are."),
    (42, "The economics of expertise", "Explore how pricing, capacity and the cost of review can affect the economics of professional services."),
    (48, "My leadership perspective", "Where I’d invest the time that teams gain and how I’d judge the benefit to clients."),
)
PUBLIC_SERVICES = "The_State_of_AI_in_Public_Services_and_Healthcare_December_2026.pdf"
PUBLIC_SERVICES_SAMPLES = (
    (2, "AI in Swedish screening", "What the MASAI trial found about radiologists’ workload and cancer detection."),
    (12, "What Kalmar asked the regulator", "How a municipality and Sweden’s privacy regulator examined the use of AI to transcribe sensitive conversations."),
    (18, "From reading time to patient care", "Where could a screening team put the time it saves, and what would change for patients?"),
    (26, "Where I would invest", "Why I would follow a caseworker’s time savings all the way to the resident waiting for a call."),
)
SAMPLES = (
    (13, "Evidence of industrial adoption", "How much weight should a prototype carry in an investment decision?"),
    (29, "Industrial AI and business value", "When would the savings from automated inspection cover its costs?"),
    (43, "Leadership and accountability", "What to record when you approve an investment and who owns the result."),
)


def download(event, filename=PDF):
    slug, number = {PDF: ("manufacturing", "01"), RETAIL: ("retail", "02"),
                    FINANCE: ("finance", "03"), SERVICES: ("services", "04"), PUBLIC_SERVICES: ("public-services", "05")}[filename]
    preview = f"handbook-{slug}-preview.pdf"
    preview_pages = 7 if slug == "public-services" else 5
    if handbooks_available():
        full_cta = (
            f'<a class="hb-action" href="?page=readers&amp;handbook={slug}" target="_self" '
            f'data-hq-event="handbooks_full_access_{event}">Get the full handbook <span aria-hidden="true">→</span></a>'
        )
        note = f"The {preview_pages}-page preview is open to everyone. The complete handbook is included with your free reader account."
    else:
        full_cta = f'<span class="hb-action hb-release-pending" aria-disabled="true" role="button">{RELEASE_CTA}</span>'
        note = f"Read the {preview_pages}-page preview now. The complete handbook will be available from {RELEASE_LABEL} with a free reader account."
    return (
        f'<div class="hb-actions" aria-label="Volume {number} download options">'
        f'<a class="hb-action hb-preview" href="{preview_href(slug)}" download="{preview}" '
        f'target="_blank" rel="noopener" data-hq-event="handbooks_preview_{event}">Download free preview <span aria-hidden="true">↓</span></a>'
        f'{full_cta}</div><p class="hb-access-note">{note}</p>'
    )


def handbooks() -> str:
    access_note = (
        "Start with any free preview, no account needed. The complete handbooks are free too. Sign in, or create a reader account and confirm your email to download all five volumes."
        if handbooks_available() else
        f"Explore the free previews today. All five complete handbooks launch on <strong>{RELEASE_LABEL}</strong>. "
        'You can <a class="hb-register-ahead" href="?page=readers" target="_self">create a free reader account</a> now and be ready for release.'
    )
    samples = "".join(
        f'<figure><a href="app/static/handbook-{num}.jpg?v=20261219b" target="_blank" rel="noopener" '
        f'aria-label="Enlarge page {num} in a new tab"><img loading="lazy" width="864" height="1221" '
        f'src="app/static/handbook-{num}.jpg?v=20261219b" alt="{title}, page {num}"><span>Page {num} ↗</span></a>'
        f'<figcaption><h3>{title}</h3><p>{summary}</p></figcaption></figure>'
        for num, title, summary in SAMPLES
    )
    retail_samples = "".join(
        f'<figure><a href="app/static/retail-{num}.jpg?v=20261219b" target="_blank" rel="noopener" '
        f'aria-label="Enlarge page {num} in a new tab"><img loading="lazy" width="864" height="1221" '
        f'src="app/static/retail-{num}.jpg?v=20261219b" alt="{title}, page {num}"><span>Page {num} ↗</span></a>'
        f'<figcaption><h3>{title}</h3><p>{summary}</p></figcaption></figure>'
        for num, title, summary in RETAIL_SAMPLES
    )
    finance_samples = "".join(
        f'<figure><a href="app/static/finance-dec2026-{num}.jpg?v=20261219b" target="_blank" rel="noopener" '
        f'aria-label="Enlarge page {num} in a new tab"><img loading="lazy" width="864" height="1221" '
        f'src="app/static/finance-dec2026-{num}.jpg?v=20261219b" alt="{title}, page {num}"><span>Page {num} ↗</span></a>'
        f'<figcaption><h3>{title}</h3><p>{summary}</p></figcaption></figure>'
        for num, title, summary in FINANCE_SAMPLES
    )
    services_samples = "".join(
        f'<figure><a href="app/static/services-dec2026-{num}.jpg?v=20261219b" target="_blank" rel="noopener" '
        f'aria-label="Enlarge page {num} in a new tab"><img loading="lazy" width="864" height="1221" '
        f'src="app/static/services-dec2026-{num}.jpg?v=20261219b" alt="{title}, page {num}"><span>Page {num} ↗</span></a>'
        f'<figcaption><h3>{title}</h3><p>{summary}</p></figcaption></figure>'
        for num, title, summary in SERVICES_SAMPLES
    )
    public_services_samples = "".join(
        f'<figure><a href="app/static/public-services-dec2026-{num}.jpg?v=20261219b" target="_blank" rel="noopener" '
        f'aria-label="Enlarge page {num} in a new tab"><img loading="lazy" width="864" height="1221" '
        f'src="app/static/public-services-dec2026-{num}.jpg?v=20261219b" alt="{title}, page {num}"><span>Page {num} ↗</span></a>'
        f'<figcaption><h3>{title}</h3><p>{summary}</p></figcaption></figure>'
        for num, title, summary in PUBLIC_SERVICES_SAMPLES
    )
    return STYLE + nav("handbooks") + f"""
<main id="hb" aria-labelledby="hb-title">
<section class="hb-hero" data-analytics-section="handbooks-series"><div class="hb-wrap hb-opening">
<div class="hb-label">Annual Executive Handbooks &nbsp; / &nbsp; Jair Ribeiro</div>
<h1 id="hb-title">The State of AI in Sweden</h1>
<p class="hb-intro">The State of AI in Sweden is an annual executive research series for business and public-sector leaders. The 2027 volumes examine how organisations are adopting AI, what the evidence says about its value and what leaders should consider when deciding where to invest, when to expand and how to manage risk.</p>
<p class="hb-intro">Each of the five handbooks brings together Swedish and European research, documented sector examples and my experience leading enterprise AI and data work. The aim is to offer a clear view of each sector and a leadership perspective on the year ahead.</p>
<p class="hb-access-note">{access_note}</p>
<nav class="hb-index" aria-label="Choose a handbook"><a href="#handbook-manufacturing">01 Manufacturing</a> <a href="#handbook-retail">02 Retail</a> <a href="#handbook-finance">03 Finance</a> <a href="#handbook-services">04 Professional services</a> <a href="#handbook-public-services" data-hq-event="handbooks_public-services_highlight">05 Public services &amp; healthcare</a></nav></div></section>
<section class="hb-hero" id="handbook-manufacturing"><div class="hb-wrap hb-grid"><div>
<div class="hb-now"><div class="hb-label">Volume 01 &nbsp; / &nbsp; {SERIES_EDITION}</div>
<h2>Manufacturing &amp; Automotive</h2>
<p>Explore AI adoption in Swedish manufacturing and automotive operations, from production and quality to the business value of AI and the conditions needed for successful adoption across sites.</p>
{download("manufacturing")}
<p class="hb-meta">48 pages · English · Full PDF · 10.17 MB</p></div>
</div><div class="hb-cover"><img src="app/static/handbook-1.jpg?v=20261219b" width="864" height="1221" fetchpriority="high" alt="Volume 01 cover showing a passenger car assembly line"></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-samples">
<div class="hb-label">Inside Volume 01</div><h2>Industrial AI: adoption, performance and scale</h2>
<p class="hb-lede">The handbook brings together industrial research, practical examples and leadership considerations. The selected pages examine the strength of the evidence, the economics of industrial AI and the responsibilities that accompany investment and adoption.</p>
<div class="hb-samples">{samples}</div>
<div class="hb-note"><strong>Research and scope</strong><p>31 sources reviewed in 2026, including Statistics Sweden, Eurostat and Swedish industrial research. I distinguish measured results from company accounts and research aims. The financial examples are illustrative.</p></div><a class="hb-link" href="#hb-title">All five volumes ↑</a></section>
<section class="hb-hero" id="handbook-retail"><div class="hb-wrap hb-grid"><div><div class="hb-now"><div class="hb-label">Volume 02 &nbsp; / &nbsp; {SERIES_EDITION}</div>
<h2>Retail &amp; Consumer Business</h2>
<p>Explore how Swedish retailers and consumer businesses are adopting AI across forecasting, customer experience and commercial operations, and what those changes mean for both shoppers and business performance.</p>
{download("retail_hero", RETAIL)}
<p class="hb-meta">29 pages · English · Full PDF · 0.68 MB</p></div>
</div><div class="hb-cover"><img src="app/static/retail-1.jpg?v=20261219b" width="864" height="1221" loading="lazy" alt="The State of AI in Retail and Consumer Business, Volume 02"></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-retail">
<div class="hb-label">Inside Volume 02</div><h2>AI adoption, customer experience and commercial value</h2>
<p class="hb-lede">The selected pages examine consumer attitudes, the use of AI in retail operations and the relationship between better decisions and customer outcomes. The handbook considers how leaders can judge the value of AI while preserving customer choice.</p>
<div class="hb-samples">{retail_samples}</div>
<div class="hb-note"><strong>Research and scope</strong><p>29 public sources. I separate Swedish findings from international group results and distinguish pilots from reported outcomes.</p></div><a class="hb-link" href="#hb-title">All five volumes ↑</a></section>
<section class="hb-hero" id="handbook-finance"><div class="hb-wrap hb-grid"><div><div class="hb-now"><div class="hb-label">Volume 03 &nbsp; / &nbsp; {SERIES_EDITION}</div>
<h2>Banking, Finance &amp; Insurance</h2>
<p>Explore AI adoption across Swedish banking, finance and insurance, and how the opportunities for business value and better services sit alongside regulatory responsibilities, reliance on technology providers and risks shared across the financial system.</p>
{download("finance_hero", FINANCE)}
<p class="hb-meta">41 pages · English · Full PDF · 0.41 MB</p></div>
</div><div class="hb-cover"><img src="app/static/finance-dec2026-1.jpg?v=20261219b" width="864" height="1221" loading="lazy" alt="Volume 03, Banking, Finance and Insurance. Financial services professionals discussing work in a Nordic office."></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-finance">
<div class="hb-label">Inside Volume 03</div><h2>AI adoption, financial risk and market resilience</h2>
<p class="hb-lede">The selected pages examine AI use in Swedish financial firms, developments in investment services and the implications of shared models and suppliers for market stability. The handbook also offers a perspective on the year ahead.</p>
<div class="hb-samples hb-services-samples">{finance_samples}</div>
<div class="hb-note"><strong>Research and scope</strong><p>36 linked references and nine company examples. I draw on Swedish and European supervisory research, company disclosures and independent studies. The closing chapter gives my outlook for 2027.</p></div><a class="hb-link" href="#hb-title">All five volumes ↑</a></section>
<section class="hb-hero" id="handbook-services"><div class="hb-wrap hb-grid"><div><div class="hb-now"><div class="hb-label">Volume 04 &nbsp; / &nbsp; {SERIES_EDITION}</div>
<h2>Professional &amp; Business Services</h2>
<p>Explore how AI is changing professional work across consulting, law, accounting and other business services, with a focus on expertise, service quality, the economics of delivery and the value clients receive.</p>
{download("services_hero", SERVICES)}
<p class="hb-meta">57 pages · English · Full PDF · 0.74 MB</p></div>
</div><div class="hb-cover"><img src="app/static/services-dec2026-1.jpg?v=20261219b" width="864" height="1221" loading="lazy" alt="Volume 04, Professional and Business Services. Teams working in a Nordic office at dusk."></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-services">
<div class="hb-label">Inside Volume 04</div><h2>Professional expertise, service economics and client value</h2>
<p class="hb-lede">The selected pages examine Swedish adoption patterns, the cost of professional review and how AI may affect the economics of expertise. The handbook considers how different business models shape the value of AI for firms and their clients.</p>
<div class="hb-samples hb-services-samples">{services_samples}</div>
<div class="hb-note"><strong>Research and scope</strong><p>30 linked references reviewed in 2026. I distinguish Swedish estimates from international research and company reports. The investment comparison is illustrative.</p></div><a class="hb-link" href="#hb-title">All five volumes ↑</a></section>
<section class="hb-hero" id="handbook-public-services"><div class="hb-wrap hb-grid"><div><div class="hb-now"><div class="hb-label">Volume 05 &nbsp; / &nbsp; {SERIES_EDITION}</div>
<h2>Public Services &amp; Healthcare</h2>
<p>Explore the role of AI in Swedish public services and healthcare, from administrative work and case handling to clinical support, and what it takes for these changes to improve services for patients and residents.</p>
{download("public_services_hero", PUBLIC_SERVICES)}
<p class="hb-meta">39 pages · English · Full PDF · 0.83 MB</p></div>
</div><div class="hb-cover"><img src="app/static/public-services-dec2026-1.jpg?v=20261219b" width="864" height="1221" loading="lazy" alt="Volume 05, Public Services and Healthcare. Swedish public-service and healthcare building at dusk."></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-public-services">
<div class="hb-label">Inside Volume 05</div><h2>AI in public services, healthcare and citizen outcomes</h2>
<p class="hb-lede">The selected pages draw on Swedish clinical and municipal examples to explore the evidence for AI, the responsibilities involved in its adoption and how changes in workload may translate into better access, care and public services.</p>
<div class="hb-samples hb-services-samples">{public_services_samples}</div>
<div class="hb-note"><strong>Research and scope</strong><p>39 linked sources reviewed in 2026, including Swedish authorities, regional reports and peer-reviewed clinical research. The scorecard, action plan and three fillable tools support management decisions. Seek professional advice on legal or clinical questions.</p></div><a class="hb-link" href="#hb-title">All five volumes ↑</a></section>
<section class="hb-wrap hb-section hb-author"><div><div class="hb-label">A note from Jair Ribeiro</div>
<h2>Connecting sector research with executive decisions</h2>
<p>My career has taken me from enterprise technology and analytics to leading AI and data teams, shaping AI strategy, governance and adoption, and supporting business leaders in investment decisions. That experience shapes how I assess AI: the quality of the evidence, the value it can create and what needs to change in an organisation to sustain it.</p>
<p>Living in Sweden, I bring that perspective to this annual research. My aim is to connect what we know about AI adoption today with the business and operational choices leaders will face in the year ahead, while making clear where the evidence ends and my own judgment begins.</p>
<a class="hb-link" href="?page=impact" target="_self">Explore my enterprise AI leadership experience →</a></div>
<div class="hb-end"><div class="hb-label">Volume 05</div><h3>Public Services &amp; Healthcare</h3>{download("public_services_end", PUBLIC_SERVICES)}</div></section>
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
#hb .hb-grid{padding:clamp(32px,4vw,56px) 0}
#hb .hb-intro,#hb .hb-lede{font-size:clamp(17px,1.5vw,20px);max-width:780px}
#hb .hb-opening{padding:48px 0 32px;border-bottom:1px solid #53746f}
#hb .hb-opening .hb-intro{max-width:960px}
#hb .hb-opening .hb-intro + .hb-intro{margin-top:14px}
#hb .hb-opening .hb-access-note{max-width:900px;margin-top:18px;font-size:15px;line-height:1.55}
#hb .hb-author p + p{margin-top:14px}
#hb .hb-index{display:flex;flex-wrap:wrap;gap:6px 20px;margin-top:22px}
#hb .hb-index a{color:#95ebd6;font-size:15px;font-weight:650;line-height:1.5;padding:11px 0;text-underline-offset:5px}
#hb [id],#hb [id]:target{scroll-margin-top:96px}

#hb .hb-now h2{font-size:clamp(26px,2.5vw,35px);margin:10px 0}
#hb .hb-meta{font-size:14px;margin-top:12px;color:#d0dfdc}
#hb .hb-cover{width:88%;max-width:410px;justify-self:center;transform:rotate(3deg);border:1px solid #6d8a8b;box-shadow:-5px 4px #bacbc5,-8px 7px #718c8a,0 30px 45px #04171a99}
#hb img{display:block;width:100%;height:auto;border-radius:0}
#hb a.hb-action{display:inline-flex;align-items:center;justify-content:center;gap:16px;background:#95ebd6;color:#102831;font:700 16px/1.4 system-ui,sans-serif;padding:15px 22px;margin-top:21px;border-radius:6px;text-decoration:none}
#hb .hb-actions{display:flex;flex-wrap:wrap;gap:12px;align-items:stretch;margin-top:18px}
#hb .hb-actions :is(a,span).hb-action{margin-top:0;font-size:14px;padding:13px 15px;min-height:44px}
#hb .hb-release-pending{display:inline-flex;align-items:center;justify-content:center;box-sizing:border-box;border:1px solid #6b918a;background:#25464b;color:#d4e5e0;font:700 14px/1.4 system-ui,sans-serif;border-radius:6px;cursor:default}
#hb .hb-register-ahead{color:#95ebd6;font-weight:650;text-underline-offset:3px}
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

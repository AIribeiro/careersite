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
    suffix = "?series=20261219"
    preview = f"handbook-{slug}-preview.pdf"
    preview_pages = 7 if slug == "public-services" else 5
    return (
        f'<div class="hb-actions" aria-label="Volume {number} download options">'
        f'<a class="hb-action hb-preview" href="app/static/{preview}{suffix}" download="{preview}" '
        f'target="_blank" rel="noopener" data-hq-event="handbooks_preview_{event}">Free preview PDF <span aria-hidden="true">↓</span></a>'
        f'<a class="hb-action" href="?page=readers&amp;handbook={slug}" target="_self" '
        f'data-hq-event="handbooks_full_access_{event}">Get full handbook <span aria-hidden="true">→</span></a>'
        f'</div><p class="hb-access-note">Preview {preview_pages} pages without signing in. A free verified reader account gives you all five full PDFs.</p>'
    )


def handbooks() -> str:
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
<div class="hb-label">Executive Handbooks &nbsp; / &nbsp; Jair Ribeiro</div>
<h1 id="hb-title">The State of AI in Sweden</h1>
<p class="hb-intro">What would make you expand an AI investment, change course or stop? In these five handbooks, I look at the evidence from Sweden and explain how I’d weigh the costs, the risks and the difference people see in their daily work.</p>
<nav class="hb-index" aria-label="Choose a handbook"><a href="#handbook-manufacturing">01 Manufacturing</a> <a href="#handbook-retail">02 Retail</a> <a href="#handbook-finance">03 Finance</a> <a href="#handbook-services">04 Professional services</a> <a href="#handbook-public-services" data-hq-event="handbooks_public-services_highlight">05 Public services &amp; healthcare</a></nav></div></section>
<section class="hb-hero" id="handbook-manufacturing"><div class="hb-wrap hb-grid"><div>
<div class="hb-now"><div class="hb-label">Volume 01 &nbsp; / &nbsp; 2027 edition</div>
<h2>Manufacturing &amp; Automotive</h2>
<p>A pilot works at one plant. Before funding the next site, I’d want to know what made it work, what it cost and which conditions the second plant can reproduce.</p>
{download("manufacturing")}
<p class="hb-meta">48 pages · English · Full PDF · 10.17 MB</p></div>
</div><div class="hb-cover"><img src="app/static/handbook-1.jpg?v=20261219b" width="864" height="1221" fetchpriority="high" alt="Volume 01 cover showing a passenger car assembly line"></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-samples">
<div class="hb-label">Inside Volume 01</div><h2>What justifies a second site?</h2>
<p class="hb-lede">Compare a prototype with a service already in use. Then test the investment case against the cost of inspection and decide who will answer for the result.</p>
<div class="hb-samples">{samples}</div>
<div class="hb-note"><strong>Research and scope</strong><p>31 sources reviewed through 18 December 2026, including Statistics Sweden, Eurostat and Swedish industrial research. I distinguish measured results from company accounts and research aims. The financial examples are illustrative.</p></div><a class="hb-link" href="#hb-title">All five volumes ↑</a></section>
<section class="hb-hero" id="handbook-retail"><div class="hb-wrap hb-grid"><div><div class="hb-now"><div class="hb-label">Volume 02 &nbsp; / &nbsp; December 2026</div>
<h2>Retail &amp; Consumer Business</h2>
<p>A store can improve its forecast and still run out of stock. I follow the decisions between an order and a shopper’s basket, from grocery replenishment to fashion returns.</p>
{download("retail_hero", RETAIL)}
<p class="hb-meta">29 pages · English · Full PDF · 0.68 MB</p></div>
</div><div class="hb-cover"><img src="app/static/retail-1.jpg?v=20261219b" width="864" height="1221" loading="lazy" alt="The State of AI in Retail and Consumer Business, Volume 02"></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-retail">
<div class="hb-label">Inside Volume 02</div><h2>Which choices will shoppers delegate?</h2>
<p class="hb-lede">Swedish surveys reveal where people welcome help with a purchase. Company reports show what retailers are trying in stores and online. Read them together to decide where customers should keep control.</p>
<div class="hb-samples">{retail_samples}</div>
<div class="hb-note"><strong>Research and scope</strong><p>29 public sources. I separate Swedish findings from international group results and distinguish pilots from reported outcomes.</p></div><a class="hb-link" href="#hb-title">All five volumes ↑</a></section>
<section class="hb-hero" id="handbook-finance"><div class="hb-wrap hb-grid"><div><div class="hb-now"><div class="hb-label">Volume 03 &nbsp; / &nbsp; December 2026</div>
<h2>Banking, Finance &amp; Insurance</h2>
<p>A bank can assess its own AI supplier. Who can see how many other firms depend on that same provider? I look at what shared models and suppliers mean for risk across Swedish financial services.</p>
{download("finance_hero", FINANCE)}
<p class="hb-meta">41 pages · English · Full PDF · 0.41 MB</p></div>
</div><div class="hb-cover"><img src="app/static/finance-dec2026-1.jpg?v=20261219b" width="864" height="1221" loading="lazy" alt="Volume 03, Banking, Finance and Insurance. Financial services professionals discussing work in a Nordic office."></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-finance">
<div class="hb-label">Inside Volume 03</div><h2>Where does risk accumulate?</h2>
<p class="hb-lede">Compare employee use of AI with systems that firms run themselves. Then consider what happens when several firms rely on similar models to make decisions in the same market.</p>
<div class="hb-samples hb-services-samples">{finance_samples}</div>
<div class="hb-note"><strong>Research and scope</strong><p>36 linked references and nine company examples. I draw on Swedish and European supervisory research, company disclosures and independent studies. The closing chapter gives my outlook for 2027.</p></div><a class="hb-link" href="#hb-title">All five volumes ↑</a></section>
<section class="hb-hero" id="handbook-services"><div class="hb-wrap hb-grid"><div><div class="hb-now"><div class="hb-label">Volume 04 &nbsp; / &nbsp; December 2026</div>
<h2>Professional &amp; Business Services</h2>
<p>Suppose a consultant drafts a report faster, but a partner spends longer checking it. How much capacity has the firm gained, and what difference will the client notice?</p>
{download("services_hero", SERVICES)}
<p class="hb-meta">57 pages · English · Full PDF · 0.74 MB</p></div>
</div><div class="hb-cover"><img src="app/static/services-dec2026-1.jpg?v=20261219b" width="864" height="1221" loading="lazy" alt="Volume 04, Professional and Business Services. Teams working in a Nordic office at dusk."></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-services">
<div class="hb-label">Inside Volume 04</div><h2>What changes for the client?</h2>
<p class="hb-lede">Across consulting, law, tax, accounting, audit and managed services, the cost of review can change the case for investment. Use the worksheets to compare alternatives under different pricing arrangements.</p>
<div class="hb-samples hb-services-samples">{services_samples}</div>
<div class="hb-note"><strong>Research and scope</strong><p>30 linked references reviewed through 19 December 2026. I distinguish Swedish estimates from international research and company reports. The investment comparison is illustrative.</p></div><a class="hb-link" href="#hb-title">All five volumes ↑</a></section>
<section class="hb-hero" id="handbook-public-services"><div class="hb-wrap hb-grid"><div><div class="hb-now"><div class="hb-label">Volume 05 &nbsp; / &nbsp; December 2026</div>
<h2>Public Services &amp; Healthcare</h2>
<p>When AI saves a caseworker time on paperwork, does a resident get a call back sooner? I follow the work from documentation to direct contact and from screening to follow-up care.</p>
{download("public_services_hero", PUBLIC_SERVICES)}
<p class="hb-meta">39 pages · English · Full PDF · 0.83 MB</p></div>
</div><div class="hb-cover"><img src="app/static/public-services-dec2026-1.jpg?v=20261219b" width="864" height="1221" loading="lazy" alt="Volume 05, Public Services and Healthcare. Swedish public-service and healthcare building at dusk."></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-public-services">
<div class="hb-label">Inside Volume 05</div><h2>What changes for patients and residents?</h2>
<p class="hb-lede">The MASAI screening trial and Kalmar’s work on transcription raise a question for anyone funding a service. How will the team know whether the time it saves improves access or care?</p>
<div class="hb-samples hb-services-samples">{public_services_samples}</div>
<div class="hb-note"><strong>Research and scope</strong><p>39 linked sources reviewed through 19 December 2026, including Swedish authorities, regional reports and peer-reviewed clinical research. The scorecard, action plan and three fillable tools support management decisions. Seek professional advice on legal or clinical questions.</p></div><a class="hb-link" href="#hb-title">All five volumes ↑</a></section>
<section class="hb-wrap hb-section hb-author"><div><div class="hb-label">A note from Jair Ribeiro</div>
<h2>Why I wrote this series</h2>
<p>At Volvo Trucks, I led analytics work. At MSX, I led AI and data teams and helped business leaders decide which ideas to fund. That experience shapes how I look at AI today. If a team gets a forecast a day earlier, which decision can it make in time?</p>
<p>Living in Gothenburg, I wanted to see how people across Sweden answer that question. In each handbook, I explain where the evidence ends and how I’d approach the decision.</p>
<a class="hb-link" href="?page=impact" target="_self">How I’ve led AI and data teams →</a></div>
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
#hb .hb-index{display:flex;flex-wrap:wrap;gap:6px 20px;margin-top:22px}
#hb .hb-index a{color:#95ebd6;font-size:15px;font-weight:650;line-height:1.5;padding:11px 0;text-underline-offset:5px}
#hb [id],#hb [id]:target{scroll-margin-top:96px}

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

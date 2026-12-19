"""Public executive handbook series. No member session or CMS dependency."""
from html import escape
from site_components import nav, footer

PDF = "The_State_of_AI_in_Swedish_Manufacturing_and_Automotive_2027.pdf"
RETAIL = "The_State_of_AI_in_Retail_and_Consumer_Business_2027.pdf"
RETAIL_SAMPLES = (
    (27, "Question the returns target", "See why a fall in returns could hide lost sales and how to measure both."),
    (32, "Find the break-even point", "Compare first-year and recurring costs as the share of genuinely new sales changes."),
    (47, "Make the funding decision", "See why a six-month delay changes the vote in a worked investment example."),
)
FINANCE = "The_State_of_AI_in_Banking_Finance_and_Insurance_2027.pdf"
FINANCE_SAMPLES = (
    (16, "Read complaint figures carefully", "See which disputes reach a ruling and why the figures cannot tell you how often AI was wrong."),
    (24, "Test the financial case", "Change two assumptions and see a monthly gain of SEK 30,000 become a loss of SEK 70,000 in a worked example."),
    (27, "Decide who can intervene", "Use the fillable PDF to record what the system may do, who can stop it and when to review that authority."),
)
UPCOMING = (
    ("Professional & Business Services", "When an assignment takes fewer hours, who benefits?",
     "AI-assisted research, delivery and quality review. How pricing and client agreements shape the value of time saved.", "#66448a"),
    ("Public Services & Healthcare", "Did the person waiting for help get a better service?",
     "Case handling, clinical support and staff workload. How to assess access, waiting times and the decisions that need professional judgement.", "#805065"),
)
SAMPLES = (
    (13, "Read the evidence", "See which findings come from a pilot, a simulation or a service already on offer."),
    (29, "Check the economics", "Change one assumption and see when three years of savings turn into a loss."),
    (43, "Record the decision", "Use six fillable fields to document the comparison, costs, risks and next review."),
)


def download(event, filename=PDF):
    slug, number = {PDF: ("manufacturing", "01"), RETAIL: ("retail", "02"),
                    FINANCE: ("finance", "03")}[filename]
    preview = f"handbook-{slug}-preview.pdf"
    return (
        f'<div class="hb-actions" aria-label="Volume {number} download options">'
        f'<a class="hb-action hb-preview" href="app/static/{preview}" download="{preview}" '
        f'target="_blank" rel="noopener" data-hq-event="handbooks_preview_{event}">Free preview PDF <span aria-hidden="true">↓</span></a>'
        f'<a class="hb-action" href="?page=readers&amp;handbook={slug}" target="_self" '
        f'data-hq-event="handbooks_full_access_{event}">Get full handbook <span aria-hidden="true">→</span></a>'
        f'</div><p class="hb-access-note">Preview: 5 pages, no account needed. Full PDF: free verified reader account.</p>'
    )


def handbooks() -> str:
    upcoming = "".join(
        f'<article class="hb-future" style="--volume:{colour}">'
        f'<div class="hb-id"><span>0{i}</span><small>Available soon</small></div>'
        f'<h3>{escape(title)}</h3><strong>{escape(question)}</strong><p>{escape(scope)}</p></article>'
        for i, (title, question, scope, colour) in enumerate(UPCOMING, 4)
    )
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
        f'<figure><a href="app/static/finance-{num}.jpg" target="_blank" rel="noopener" '
        f'aria-label="Enlarge page {num} in a new tab"><img loading="lazy" width="864" height="1221" '
        f'src="app/static/finance-{num}.jpg" alt="{title}, page {num}"><span>Page {num} ↗</span></a>'
        f'<figcaption><h3>{title}</h3><p>{summary}</p></figcaption></figure>'
        for num, title, summary in FINANCE_SAMPLES
    )
    return STYLE + nav("handbooks") + f"""
<main id="hb" aria-labelledby="hb-title">
<section class="hb-hero" id="handbook-manufacturing" data-analytics-section="handbooks-series">
<div class="hb-wrap hb-grid"><div>
<div class="hb-label">2027 Executive Handbooks &nbsp; / &nbsp; Jair Ribeiro</div>
<h1 id="hb-title">The State of AI<br>in Sweden</h1>
<p class="hb-intro">How are Swedish businesses and public services using AI today? Across five sectors, I explore where AI is already part of everyday work, what’s still being tested and where I see the biggest changes ahead in 2027.</p><p class="hb-access-note">Download the free previews below. A verified reader account unlocks all complete editions.</p>
<div class="hb-now"><div class="hb-label">Volume 01 &nbsp; / &nbsp; Available now</div>
<h2>Manufacturing &amp; Automotive</h2>
<p>Take one proposal from the factory floor to a funding decision. Compare the costs of a local trial with what it takes to repeat the result at another site.</p>
{download("manufacturing")}
<p class="hb-meta">48 pages · English · 9.7 MB · Full edition</p></div>
</div><div class="hb-cover"><img src="app/static/handbook-1.jpg" width="864" height="1221" fetchpriority="high" alt="Volume 01 cover showing a passenger car assembly line"></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-samples">
<div class="hb-label">Inside volume 01</div><h2>Bring a proposal to your next review</h2>
<p class="hb-lede">Start with a decision your team has to make. These three pages show how to question a claim, test the numbers and agree on the next step. Select a page to read it in full.</p>
<div class="hb-samples">{samples}</div>
<div class="hb-note"><strong>Research and scope</strong><p>The 2027 edition draws on 31 sources reviewed through 18 December 2026, including Statistics Sweden, Eurostat and Swedish industrial research. I distinguish company accounts and research aims from measured results. The financial examples are illustrative.</p></div></section>
<section class="hb-hero" id="handbook-retail"><div class="hb-wrap hb-grid"><div><div class="hb-now"><div class="hb-label">Volume 02 &nbsp; / &nbsp; Available now</div>
<h2>Retail &amp; Consumer Business</h2>
<p>A shopper follows a recommendation and buys. Would they have bought anyway? Test what AI adds to margin after discounts, returns and the cost of running it.</p>
{download("retail_hero", RETAIL)}
<p class="hb-meta">61 pages · English · 0.8 MB · Full edition</p></div>
</div><div class="hb-cover"><img src="app/static/retail-1.jpg" width="864" height="1221" loading="lazy" alt="The State of AI in Retail and Consumer Business, Volume 02"></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-retail">
<div class="hb-label">Inside Volume 02 &nbsp; / &nbsp; Commercial AI</div>
<h2>Which sales did AI actually create?</h2>
<p class="hb-lede">Follow decisions in Swedish grocery, fashion, home goods and consumer brands. Use five fillable worksheets to choose a comparison, test the economics, assign responsibility and set a 90-day review.</p>
<div class="hb-samples">{retail_samples}</div>
<div class="hb-note"><strong>2027 edition · Version 1.0 · 18 December 2026</strong><p>The 38 sources include Swedish statistics, field experiments and company reports. The handbook separates reported results from estimates. The investment examples use illustrative figures.</p></div></section>
<section class="hb-hero" id="handbook-finance"><div class="hb-wrap hb-grid"><div><div class="hb-now"><div class="hb-label">New release &nbsp; / &nbsp; Volume 03</div>
<h2>Banking, Finance &amp; Insurance</h2>
<p>A corrected invoice arrives just before an insurer pays a claim. Who can change the decision? Follow the case from the first recommendation to the customer receiving the right amount.</p>
{download("finance_hero", FINANCE)}
<p class="hb-meta">35 pages · English · 0.71 MB · Full edition</p></div>
</div><div class="hb-cover"><img src="app/static/finance-1.jpg?v=2" width="864" height="1221" loading="lazy" alt="Volume 03, Banking, Finance and Insurance. An adviser and customer review an invoice."></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-finance">
<div class="hb-label">Inside Volume 03 &nbsp; / &nbsp; Regulated AI</div>
<h2>How much authority should AI have?</h2>
<p class="hb-lede">Compare seven organisations’ approaches to service, fraud detection and claims. Bring four fillable worksheets to your next review to set decision limits, test a customer challenge, check costs and plan a 90-day trial.</p>
<div class="hb-samples">{finance_samples}</div>
<div class="hb-note"><strong>2027 edition · Version 1.0 · 19 December 2026</strong><p>31 linked sources include Swedish dispute statistics, supervisory guidance and independent research. The claim and financial calculations are illustrative. Select a preview to enlarge it.</p></div></section>
<section class="hb-plan" data-analytics-section="handbooks-upcoming"><div class="hb-wrap hb-section">
<div class="hb-label">Volumes 04–05 &nbsp; / &nbsp; In preparation</div><h2>Two more sectors in the series</h2>
<p class="hb-lede">Each planned handbook starts with a decision specific to the people doing the work and those who depend on it.</p>
<div class="hb-volumes">{upcoming}</div></div></section>
<section class="hb-wrap hb-section hb-author"><div><div class="hb-label">A note from Jair Ribeiro</div>
<h2>Why I’m writing these handbooks</h2>
<p>My career has taken me from IT infrastructure in Italy and IBM Watson in Poland to shaping AI strategy across Europe and leading enterprise AI and data teams. Along the way, I’ve worked with people in technology, consumer goods, manufacturing and services. I keep coming back to the same question. Why does an idea that works well in one organisation struggle to find a place in another?</p>
<p>Living in Sweden, I’m curious about what we can learn by looking across sectors. In these handbooks, I bring together what organisations are doing with AI today, what their experiences can teach us and my own view of what to watch in 2027.</p>
<a class="hb-link" href="?page=about" target="_self">About Jair Ribeiro →</a></div>
<div class="hb-end"><div class="hb-label">Latest volume &nbsp; / &nbsp; 03</div><h3>Banking, Finance &amp; Insurance</h3>{download("finance_end", FINANCE)}</div></section>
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


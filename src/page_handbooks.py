"""Public executive handbook series. No member session or CMS dependency."""
from html import escape
from site_components import nav, footer

PDF = "The_State_of_AI_in_Swedish_Manufacturing_and_Automotive_2027.pdf"
UPCOMING = (
    ("Retail & Consumer Business", "Which sales did the recommendation actually create?",
     "Demand forecasting, assortment and personalisation. How to test incremental margin after discounts, returns and stockouts.", "#924522"),
    ("Banking, Finance & Insurance", "Who can challenge a decision when the model gets it wrong?",
     "Fraud alerts, credit assessment and claims. How to weigh faster decisions against false alarms, customer recourse and the cost of review.", "#28528c"),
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


def download(event):
    return (f'<a class="hb-action" href="app/static/{PDF}" download="{PDF}" '
            f'target="_blank" rel="noopener" data-hq-event="handbooks_download_{event}">'
            'Download the free PDF <span aria-hidden="true">↓</span></a>')


def handbooks() -> str:
    upcoming = "".join(
        f'<article class="hb-future" style="--volume:{colour}">'
        f'<div class="hb-id"><span>0{i}</span><small>Available soon</small></div>'
        f'<h3>{escape(title)}</h3><strong>{escape(question)}</strong><p>{escape(scope)}</p></article>'
        for i, (title, question, scope, colour) in enumerate(UPCOMING, 2)
    )
    samples = "".join(
        f'<figure><a href="app/static/handbook-{num}.jpg" target="_blank" rel="noopener" '
        f'aria-label="Enlarge page {num} in a new tab"><img loading="lazy" width="864" height="1221" '
        f'src="app/static/handbook-{num}.jpg" alt="{title}, page {num}"><span>Page {num} ↗</span></a>'
        f'<figcaption><h3>{title}</h3><p>{summary}</p></figcaption></figure>'
        for num, title, summary in SAMPLES
    )
    return STYLE + nav("handbooks") + f"""
<main id="hb" aria-labelledby="hb-title">
<section class="hb-hero" data-analytics-section="handbooks-series">
<div class="hb-wrap hb-grid"><div>
<div class="hb-label">2027 Executive Handbooks &nbsp; / &nbsp; Jair Ribeiro</div>
<h1 id="hb-title">The State of AI<br>in Sweden</h1>
<p class="hb-intro">Which AI investments deserve another year of funding? In five sector handbooks, I examine what Swedish companies and public services are trying, what the evidence supports and what leaders still need to measure.</p>
<div class="hb-now"><div class="hb-label">Volume 01 &nbsp; / &nbsp; Available now</div>
<h2>Manufacturing &amp; Automotive</h2>
<p>Take one proposal from the factory floor to a funding decision. Compare the costs of a local trial with what it takes to repeat the result at another site.</p>
{download("hero")}
<p class="hb-meta">48 pages · English · 9.7 MB · No registration</p></div>
</div><div class="hb-cover"><img src="app/static/handbook-1.jpg" width="864" height="1221" fetchpriority="high" alt="Volume 01 cover showing a passenger car assembly line"></div></div></section>
<section class="hb-wrap hb-section" data-analytics-section="handbooks-samples">
<div class="hb-label">Inside volume 01</div><h2>Bring a proposal to your next review</h2>
<p class="hb-lede">Start with a decision your team has to make. These three pages show how to question a claim, test the numbers and agree on the next step. Select a page to read it in full.</p>
<div class="hb-samples">{samples}</div>
<div class="hb-note"><strong>Research and scope</strong><p>The 2027 edition draws on 31 sources reviewed through 18 December 2026, including Statistics Sweden, Eurostat and Swedish industrial research. I distinguish company accounts and research aims from measured results. The financial examples are illustrative.</p></div></section>
<section class="hb-plan" data-analytics-section="handbooks-upcoming"><div class="hb-wrap hb-section">
<div class="hb-label">Volumes 02–05 &nbsp; / &nbsp; In preparation</div><h2>Four more sectors in the series</h2>
<p class="hb-lede">Each planned handbook starts with a decision specific to the people doing the work and those who depend on it.</p>
<div class="hb-volumes">{upcoming}</div></div></section>
<section class="hb-wrap hb-section hb-author"><div><div class="hb-label">A note from Jair Ribeiro</div>
<h2>Why I’m writing these handbooks</h2>
<p>Working in commercial vehicle analytics taught me that a warranty claim and a missed delivery can tell two very different stories about the same fault. Later, leading an enterprise AI and data centre of excellence, I had to decide which proposals deserved funding. I write from Gothenburg for people weighing those choices in their own organisations.</p>
<a class="hb-link" href="?page=about" target="_self">About Jair Ribeiro →</a></div>
<div class="hb-end"><div class="hb-label">Available now &nbsp; / &nbsp; 01</div><h3>Manufacturing &amp; Automotive</h3>{download("end")}</div></section>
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

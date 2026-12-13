"""Work–Value Loop product experience: public evaluation, Reader tools, optional Advisory."""
from site_components import nav, footer
from work_value_navigation import studio_navigation
from work_value_photography import studio_photo
from work_value_handbook_images import STYLE as HANDBOOK_IMAGE_STYLE, screenshot_html

PRODUCT_CSS = """
<style>
.site .wvl-product,.site .wvl-feature{--wvl-ink:#142b40;--wvl-muted:#536779;--wvl-paper:#f6f3ed;--wvl-white:#fffdf9;--wvl-line:#ddd7cb;--wvl-accent:#a36b48;color:var(--wvl-ink)}
.site .wvl-product{background:var(--wvl-paper)}
.site .wvl-product p,.site .wvl-feature p{line-height:1.65}
.site .wvl-kicker{display:block;color:#a36b48;font:800 11px/1.5 Arial,sans-serif;letter-spacing:.13em;text-transform:uppercase;margin:0 0 12px}
.site .wvl-hero{padding:clamp(44px,6.5vw,86px) 0;background:#0d1d2e;color:#f8f6f0;border-bottom:3px solid #c3936b}
.site .wvl-hero .wvl-kicker{color:#e2b894}
.site .wvl-hero-grid{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);align-items:center;gap:clamp(24px,5vw,68px)}
.site .wvl-name{font:700 14px/1.35 Arial,sans-serif;color:#dce7ec;margin:0 0 20px}
.site .wvl-hero h1{font:500 clamp(40px,5.4vw,70px)/1.07 Georgia,serif;letter-spacing:-.04em;margin:0;max-width:760px;color:#fff}
.site .wvl-hero .wvl-lede{font-size:clamp(16px,1.7vw,20px);color:#c7d4df;max-width:680px;margin:20px 0}
.site .wvl-micro{font-size:12px;color:var(--wvl-muted);margin:12px 0 0}
.site .wvl-hero .wvl-micro{color:#b6c4d2}
.site .wvl-hero .wvl-sample .wvl-micro{color:#536779}
.site .wvl-actions{display:flex;flex-wrap:wrap;gap:10px;margin:23px 0 10px;align-items:center}
.site .wvl-link{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:12px 19px;background:#193b50;color:#fff!important;text-decoration:none!important;font:750 13px/1.35 Arial,sans-serif;border:1px solid #193b50;text-align:center}
.site .wvl-link:hover{background:#28556a}
.site .wvl-link.secondary{background:transparent;color:var(--wvl-ink)!important;border-color:#536779}
.site .wvl-hero .wvl-link{background:#e2b894;border-color:#e2b894;color:#142b40!important}
.site .wvl-hero .wvl-link.secondary{background:transparent;color:#fff!important;border-color:#879eae}
.site .wvl-link:focus-visible{outline:3px solid #b17b58;outline-offset:3px}
.site .wvl-sample{background:#fffdf9;color:#142b40;border:1px solid #cfd8da;border-radius:12px;overflow:hidden;box-shadow:0 18px 55px rgba(0,0,0,.2)}
.site .wvl-sample-head{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:15px 20px;background:#e8eeed;border-bottom:1px solid #d5dddd;font:750 11px/1.5 Arial,sans-serif}
.site .wvl-sample-head span:last-child{font-weight:500;color:#526477;text-align:right}
.site .wvl-sample-body{padding:clamp(18px,3vw,30px)}
.site .wvl-sample-context{font-size:14px;line-height:1.6;color:#536779;margin:12px 0 18px;overflow-wrap:anywhere}
.site .wvl-sample-body h2{font:500 26px/1.2 Georgia,serif;color:#142b40;margin:0 0 8px}
.site .wvl-sample-metrics{display:grid;grid-template-columns:1fr 1fr;gap:12px;border-top:1px solid #ddd7cb;border-bottom:1px solid #ddd7cb;padding:18px 0;margin:20px 0}
.site .wvl-sample-metrics strong{display:block;font:500 clamp(32px,3.8vw,48px)/1 Georgia,serif;color:#173b50}
.site .wvl-sample-metrics span{display:block;font-size:12px;color:#536779;margin-top:8px}
.site .wvl-barline{display:flex;justify-content:space-between;gap:10px;font-size:12px;margin:14px 0 5px}
.site .wvl-track{height:11px;background:#e6e9e9;border-radius:3px;overflow:hidden}
.site .wvl-fill{display:block;height:100%;border-radius:3px}
.site .wvl-sample-note{margin-top:20px;padding:12px;background:#e8eeed;font-size:12px;line-height:1.6;color:#364f61}
.site .wvl-section{padding:clamp(42px,5vw,68px) 0;border-bottom:1px solid var(--wvl-line)}
.site .wvl-section.white{background:var(--wvl-white)}
.site .wvl-section h2{font:500 clamp(30px,4vw,47px)/1.12 Georgia,serif;letter-spacing:-.025em;margin:0 0 14px;color:var(--wvl-ink)}
.site .wvl-intro{max-width:850px;color:var(--wvl-muted);font-size:17px;margin:0 0 26px}
.site .wvl-modes{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.site .wvl-mode{display:flex;flex-direction:column;min-width:0;background:#fffdf9;border:1px solid var(--wvl-line);padding:clamp(19px,2.4vw,28px)}
.site .wvl-mode:nth-child(2){border-top:4px solid #2d6d73;padding-top:calc(clamp(19px,2.4vw,28px) - 3px)}
.site .wvl-mode h3{font:500 27px/1.18 Georgia,serif;color:var(--wvl-ink);margin:7px 0 12px}
.site .wvl-mode p{font-size:14px;color:var(--wvl-muted);margin:0 0 14px}
.site .wvl-mode ul{padding-left:19px;margin:0 0 23px;font-size:14px;line-height:1.75;color:#344b5c}
.site .wvl-mode .wvl-link{margin-top:auto;align-self:start}
.site .wvl-mode-access{display:block;font-weight:700;font-size:12px;color:#6b563e;margin-bottom:12px}
.site .wvl-modes .wvl-mode:nth-child(2) .wvl-mode-access{color:#286269}
.site .wvl-stages{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;margin:25px 0}
.site .wvl-stage{min-width:0;border-top:3px solid #a36b48;background:var(--wvl-white);padding:18px 15px;border-bottom:1px solid var(--wvl-line)}
.site .wvl-stage small{color:#9e5e37;font-weight:800;font-size:11px}
.site .wvl-stage h3{font:500 23px/1.25 Georgia,serif;margin:10px 0}
.site .wvl-stage p{font-size:13px;color:var(--wvl-muted);margin:0 0 14px}
.site .wvl-stage strong{display:block;font-size:12px;line-height:1.5;color:#173b50}
.site .wvl-note{background:#fffdf9;border-left:3px solid #a36b48;padding:18px 20px;font-size:14px;line-height:1.65}
.site .wvl-two{display:grid;grid-template-columns:1fr 1fr;gap:clamp(20px,4vw,54px);align-items:start}
.site .wvl-two h3{font:500 25px/1.2 Georgia,serif;margin:0 0 14px}
.site .wvl-two p,.site .wvl-two li{font-size:15px;color:var(--wvl-muted);line-height:1.65}
.site .wvl-faq details{border-top:1px solid var(--wvl-line);padding:17px 0}
.site .wvl-faq summary{font-weight:700;cursor:pointer;color:var(--wvl-ink)}
.site .wvl-faq details p{color:var(--wvl-muted);max-width:850px;font-size:15px}
.site .wvl-feature{background:#f6f3ed;padding:clamp(28px,4vw,48px) 0}
.site .wvl-feature-shell{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);gap:clamp(22px,4vw,50px);align-items:center;background:#fffdf9;border:1px solid #ddd7cb;border-left:4px solid #a36b48;padding:clamp(22px,4vw,44px)}
.site .wvl-feature h2{font:500 clamp(29px,3.6vw,43px)/1.12 Georgia,serif;letter-spacing:-.02em;color:#142b40;margin:0 0 12px}
.site .wvl-feature .wvl-feature-copy{font-size:15px;color:#536779;margin:0}
.site .wvl-feature-outcome{border-left:1px solid #ddd7cb;padding-left:clamp(18px,3vw,36px);min-width:0}
.site .wvl-feature-outcome strong{display:block;font:500 27px/1.2 Georgia,serif;margin:9px 0;color:#142b40}
.site .wvl-feature-outcome p{font-size:13px;color:#536779;margin:0}
.site .wvl-feature-outcome span{display:block;color:#9e5e37;font:800 10px/1.6 Arial,sans-serif;letter-spacing:.11em;text-transform:uppercase}
@media(max-width:900px),(max-device-width:900px){
.site .wvl-hero-grid,.site .wvl-feature-shell{grid-template-columns:1fr}
.site .wvl-modes{grid-template-columns:1fr}
.site .wvl-stages{grid-template-columns:repeat(2,minmax(0,1fr))}
.site .wvl-feature-outcome{border-left:0;border-top:1px solid #ddd7cb;padding:18px 0 0}
}
@media(max-width:600px),(max-device-width:600px){
.site .wvl-two,.site .wvl-stages{grid-template-columns:1fr}
.site .wvl-actions .wvl-link{width:100%}
.site .wvl-mode .wvl-link{width:100%;align-self:stretch}
.site .wvl-sample-metrics{grid-template-columns:1fr 1fr}
}

/* Editorial landing: context before access, with the original portfolio palette. */
.site .wvl-editorial-hero .wvl-hero-grid{grid-template-columns:minmax(0,1.42fr) minmax(0,.58fr);align-items:start}
.site .wvl-editorial-hero h1{font-size:clamp(39px,5vw,66px)}
.site .wvl-editorial-hero .wvl-subtitle{font:500 clamp(23px,2.7vw,34px)/1.22 Georgia,serif;color:#e2b894;margin:16px 0 24px;max-width:740px}
.site .wvl-editorial-hero .wvl-lede{font-size:16px;max-width:760px;margin:0 0 17px}
.site .wvl-hero-guide{border-left:1px solid #536779;padding:8px 0 8px 26px;margin-top:12px}
.site .wvl-hero-guide h2{font:500 27px/1.2 Georgia,serif;color:#fff;margin:0 0 12px}
.site .wvl-hero-guide p{font-size:14px;color:#c7d4df;margin:0 0 14px}
.site .wvl-hero-guide .wvl-actions{flex-direction:column;align-items:stretch}
.site .wvl-prose{max-width:850px}
.site .wvl-prose p,.site .wvl-case-copy p{font-size:16px;color:var(--wvl-muted);margin:0 0 18px}
.site .wvl-alternatives{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin:26px 0}
.site .wvl-alternative{background:var(--wvl-white);border:1px solid var(--wvl-line);border-top:3px solid #a36b48;padding:24px;min-width:0}
.site .wvl-alternative small{font-weight:800;font-size:12px;color:#9e5e37}
.site .wvl-alternative h3,.site .wvl-component h3{font:500 24px/1.2 Georgia,serif;color:var(--wvl-ink);margin:8px 0 12px}
.site .wvl-alternative p,.site .wvl-component p{font-size:15px;color:var(--wvl-muted);margin:0 0 12px}
.site .wvl-components{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin-top:26px}
.site .wvl-component{background:var(--wvl-white);border:1px solid var(--wvl-line);padding:24px;min-width:0}
.site .wvl-component:last-child{grid-column:1/-1}
.site .wvl-component .wvl-mode-access{margin:12px 0 0}
.site .wvl-case-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,.9fr);gap:clamp(24px,4vw,48px);align-items:start}
.site .wvl-case-grid .wvl-sample{box-shadow:0 8px 24px rgba(20,43,64,.08)}
.site .wvl-registration{background:#e8eeed;border:1px solid #cfd8da;border-left:4px solid #2d6d73;padding:clamp(24px,4vw,44px)}
.site .wvl-registration h2{max-width:850px}
@media(max-width:900px),(max-device-width:900px){
.site .wvl-editorial-hero .wvl-hero-grid,.site .wvl-case-grid{grid-template-columns:1fr}
.site .wvl-hero-guide{border-left:0;border-top:1px solid #536779;padding:22px 0 0;margin-top:0}
.site .wvl-hero-guide .wvl-actions{flex-direction:row;align-items:center}
.site .wvl-alternatives{grid-template-columns:1fr}
}
@media(max-width:600px),(max-device-width:600px){.site .wvl-components{grid-template-columns:1fr}.site .wvl-component:last-child{grid-column:auto}.site .wvl-hero-guide .wvl-actions{flex-direction:column;align-items:stretch}}
/* Overview only: one full-width reading surface, independent of feature cards
   on Home and Advisory. Keep safe gutters even inside a masked mobile frame. */
.site .wvl-product > section > .container{width:calc(100% - clamp(28px,5vw,88px));max-width:none;min-width:0;margin-inline:auto}
.site .wvl-product .wvl-hero-grid,.site .wvl-product .wvl-case-grid,.site .wvl-product .wvl-alternatives,.site .wvl-product .wvl-components,.site .wvl-product .wvl-stages,.site .wvl-product .wvl-modes,.site .wvl-product .wvl-two{grid-template-columns:minmax(0,1fr);gap:14px}
.site .wvl-product .wvl-hero h1,.site .wvl-product .wvl-subtitle,.site .wvl-product .wvl-lede,.site .wvl-product .wvl-intro,.site .wvl-product .wvl-prose,.site .wvl-product .wvl-registration h2,.site .wvl-product .wvl-faq details p{width:100%;max-width:none}
.site .wvl-product .wvl-hero{padding:clamp(28px,4vw,56px) 0}
.site .wvl-product .wvl-section{padding:clamp(28px,3.8vw,48px) 0}
.site .wvl-product .wvl-hero-guide{width:100%;min-width:0;border-left:0;border-top:1px solid #536779;padding:20px 0 0;margin-top:8px}
.site .wvl-product .wvl-hero-guide .wvl-actions{flex-direction:row;align-items:center;margin:14px 0}
.site .wvl-product .wvl-hero .wvl-lede{font-size:clamp(16px,1.3vw,19px);line-height:1.55}
.site .wvl-product :is(.wvl-alternative,.wvl-component,.wvl-stage,.wvl-note,.wvl-registration,.wvl-sample,.wvl-mode){width:100%;max-width:none;min-width:0;box-sizing:border-box;overflow-wrap:anywhere}
.site .wvl-product .wvl-alternative,.site .wvl-product .wvl-component,.site .wvl-product .wvl-stage{padding:clamp(16px,2vw,24px)}
.site .wvl-product .wvl-alternative h3,.site .wvl-product .wvl-component h3,.site .wvl-product .wvl-stage h3{margin:4px 0 8px}
.site .wvl-product .wvl-alternative p,.site .wvl-product .wvl-component p,.site .wvl-product .wvl-stage p{font-size:16px;margin:0 0 8px;max-width:none}
.site .wvl-product .wvl-editorial-photo--advisory{float:none;max-width:none;margin:16px 0 0}
.site .wvl-product .wvl-editorial-photo img{width:100%;height:auto;max-height:clamp(200px,32vw,420px);object-fit:cover;object-position:center}
.site .wvl-product .wvl-sample-metrics{grid-template-columns:repeat(2,minmax(0,1fr))}
.site .wvl-product .wvl-sample-context,.site .wvl-product .wvl-sample-note{font-size:15px;max-width:none}
.site .wvl-product .wvl-handbook-figure--screen{width:100%;max-width:none;margin:18px 0}
.site .wvl-product .wvl-handbook-figure--screen img{width:100%;height:auto}
@media(max-width:600px),(max-device-width:600px){
.site .wvl-product > section > .container{width:calc(100% - 28px)}
.site .wvl-product .wvl-hero-guide .wvl-actions{flex-direction:column;align-items:stretch}
.site .wvl-product .wvl-actions .wvl-link{width:100%}
}
</style>
"""

DEMO = '?page=work-value-demo'
HANDBOOK = '?page=work-value-demo&amp;view=guide'
PRODUCT = '?page=work-value-loop'
LIBRARY = '?page=readers&amp;methodology=work-value-loop'


def work_value_feature(origin: str = "home") -> str:
    """One reusable feature, not a competing Advisory service or duplicate SKU."""
    origin = "advisory" if origin == "advisory" else "home"
    return PRODUCT_CSS + f"""
<section class="wvl-feature" id="work-value-loop" data-analytics-section="{origin}-work-value-loop"><div class="container">
<div class="wvl-feature-shell"><div>
<span class="wvl-kicker">Featured decision toolkit · By Jair Ribeiro</span>
<h2>AI Decision Studio</h2>
<p class="wvl-feature-copy">Have a business process that needs to work better? Use a free guided assessment to explore the problem, compare improvements with and without AI, and identify what to investigate next. Try the interactive example or read the handbook before starting. Create a free Reader workspace when you want to save and continue your work.</p>
<div class="wvl-actions"><a class="wvl-link" href="{PRODUCT}" target="_self" data-hq-event="wvl_{origin}_product">Explore AI Decision Studio</a><a class="wvl-link secondary" href="?page=work-value-demo&amp;view=assess" target="_self" data-hq-event="wvl_{origin}_assess">Assess my business problem</a><a class="wvl-link secondary" href="{DEMO}" target="_self" data-hq-event="wvl_{origin}_demo">Explore the interactive case</a><a class="wvl-link secondary" href="{HANDBOOK}" target="_self">Read the user handbook</a></div>
<p class="wvl-micro">Public assessment, examples and handbook · Private workspace included with free Reader membership</p>
</div><div class="wvl-feature-outcome">
<span>Designed for process owners and AI leaders</span><strong>Compare three ways of doing the same work.</strong>
<p>Examine the current process, a redesign without AI, and that same redesign with AI. You can use the Studio without Advisory approval. Personal Advisory is a separate service, subject to availability.</p>
</div></div></div></section>"""


def _learning_content(view: str) -> str:
    """Preserve the detailed original content, rendering only the requested topic."""
    stages = [
        ("01", "Frame the outcome", "Define what must improve, who owns it and the baseline.", "Business Value Contract"),
        ("02", "Diagnose the system", "Find what delays or weakens the work, using actual cases.", "Process Evidence Map"),
        ("03", "Reconstruct the work", "Compare ways of doing it and decide where AI belongs.", "Future-State Work Architecture"),
        ("04", "Prove the operation", "Test quality, exceptions, controls and recovery before release.", "Operational Assurance Case"),
        ("05", "Realize the value", "Track the outcome and determine what benefit can be retained.", "Value Realization Ledger"),
    ]
    cards = "".join(
        f'<article class="wvl-stage"><small>{number}</small><h3>{name}</h3><p>{question}</p><strong>{artifact}</strong></article>'
        for number, name, question, artifact in stages
    )
    # Availability is owned by the existing Advisory catalogue, not this product page.
    from advisory_service_visibility import service_enabled
    available = service_enabled("requests")
    advisory_cta = (
        '<a class="wvl-link secondary" href="?page=advisory-access&amp;view=requests" target="_self" data-hq-event="wvl_advisory">Request an Executive Advisory review</a>'
        if available else
        '<a class="wvl-link secondary" href="?page=advisory" target="_self">View Advisory options</a>'
    )
    advisory_status = "Selective pro-bono review · Individual approval" if available else "New personal requests currently paused"
    if view == "approach":
        return f"""
<section class="wvl-section white" data-analytics-section="wvl-product-fit"><div class="container">
<h2>Why this approach matters</h2>
<div class="wvl-prose"><p>Saving time on a task does not always improve the business. Waiting, rework and approval bottlenecks may remain, while AI introduces new costs and responsibilities.</p>
<p>Before committing resources, examine what can be improved using existing tools, what AI might add beyond those changes, and how you would measure the benefit in practice. The Studio helps you organize that comparison.</p>
<p>Use the findings to have a clearer conversation with process owners, finance, technology and governance teams before you commit time or money.</p></div>
<div class="wvl-prose"><p>Whether you are reviewing an existing initiative or exploring a new idea, begin with what you know and identify the information you still need.</p></div>
{studio_photo("methodology")}
</div></section>

<section class="wvl-section" data-analytics-section="wvl-product-alternatives"><div class="container">
<h2>What you can do with AI Decision Studio</h2>
<p class="wvl-intro">Compare three ways of doing the same work, rather than assuming AI is the answer. You can apply the comparison to a new idea or an initiative already under way.</p>
<div class="wvl-alternatives">
<article class="wvl-alternative"><small>A</small><h3>Understand how work happens today</h3><p>Use suggested measurements and evidence sources to investigate delays, costs, quality and required controls. Establish a baseline from your own observations.</p></article>
<article class="wvl-alternative"><small>B</small><h3>Improve the process without AI</h3><p>Draft a revised workflow that you can edit. Look for ways to simplify, standardize or support the work using existing tools. Check that removing an activity or control would not create a new problem.</p></article>
<article class="wvl-alternative"><small>C</small><h3>Assess what AI adds</h3><p>Compare what AI could add to the redesigned process, including its extra costs, the need for human review and the risks involved. Use estimates and authorized tests to inform your decision.</p></article>
</div>
<div class="wvl-prose"><p>Depending on the assessment depth, you can obtain a preliminary recommendation, suggested actions and a record of assumptions and evidence. Use a private improvement plan to track responsibilities, tests and actual results.</p>
<p>The Decision Engine helps you identify your next decision and unresolved conditions. It cannot independently verify your evidence or replace the judgment of those accountable for the business decision.</p></div>
</div></section>

<section class="wvl-section white" data-analytics-section="wvl-product-method"><div class="container"><span class="wvl-kicker">The Work–Value Loop methodology</span><h2>A practical method behind every decision</h2><p class="wvl-intro">The Studio is based on the Enterprise AI Work–Value Loop. Its five stages help you move from understanding the problem to testing an improvement and measuring the results. Use the full assessment tools when a decision requires formal review; everyday improvements can start with simpler guidance.</p><div class="wvl-stages">{cards}</div>
<p class="wvl-note"><strong>At each formal decision point:</strong> proceed, redesign, hold or stop. Governance, data stewardship and workforce participation apply throughout. New evidence may reopen an earlier stage.</p>
<div class="wvl-actions"><a class="wvl-link secondary" href="?page=thinking&amp;article=redesigning-work-before-investing-in-enterprise-ai" target="_self">Read the thinking behind the method</a><a class="wvl-link secondary" href="/methodology/work-value-loop/decision-map" target="_self">View the executive decision map</a></div></div></section>
"""
    if view == "tools":
        return f"""
<section class="wvl-section white" data-analytics-section="wvl-product-depth"><div class="container"><h2>Start simply. Go deeper only when needed.</h2><p class="wvl-intro">Choose the business problem and outcome you want to improve. The Studio recommends a level of assessment based on the scope, risk and decision ahead, so you do not have to work through unnecessary detail.</p><div class="wvl-alternatives"><article class="wvl-alternative"><small>01</small><h3>Quick assessment</h3><p>Identify what to investigate next and receive three suggested actions based on your answers. Start here for everyday problems or early ideas.</p></article><article class="wvl-alternative"><small>02</small><h3>Business assessment</h3><p>Compare process improvements with and without AI. Estimate time, costs and potential benefits, and identify what you need to test before committing resources.</p></article><article class="wvl-alternative"><small>03</small><h3>Enterprise assessment</h3><p>Prepare a case for formal investment or release review using structured evidence, financial estimates, operational controls and the full Decision Engine. Use this level when the cost or risk calls for a more detailed review.</p></article></div>{HANDBOOK_IMAGE_STYLE}{screenshot_html("quick", screen=True)}<div class="wvl-actions"><a class="wvl-link" href="?page=work-value-demo&amp;view=assess" target="_self">Start an assessment</a></div></div></section>

<section class="wvl-section" data-analytics-section="wvl-product-components"><div class="container"><h2>Tools to help you get the work done</h2><p class="wvl-intro">Choose the tool that matches where you are today. Start publicly, then use your free workspace to keep the work together as it develops.</p>
<div class="wvl-components">
<article class="wvl-component"><h3>Get practical next steps — Guided assessment</h3><p>Describe the process and the outcome you want. Get preliminary guidance, suggested actions and, when useful, a comparison of estimated costs and benefits. Select the ? beside each guided question for instructions and an example. Choose from 20 assessment currencies, including EUR, USD, GBP and SEK.</p><span class="wvl-mode-access">Public access · No account required</span><a class="wvl-link secondary" href="?page=work-value-demo&amp;view=assess" target="_self">Start an assessment</a></article>
<article class="wvl-component"><h3>Learn at your own pace — User Handbook</h3><p>Follow practical guidance for each step, understand what evidence to collect and learn how to interpret the recommendations. Use the illustrated handbook as a reference while you work, with field-by-field instructions, calculation examples and help interpreting results.</p><span class="wvl-mode-access">Public access · No account required</span><a class="wvl-link secondary" href="{HANDBOOK}" target="_self">Read the handbook</a></article>
<article class="wvl-component"><h3>Learn by experimenting — Interactive Case Lab</h3><p>Try a fictional business case before using your own information. Change assumptions about time, costs, quality and controls and see how the decision changes.</p><span class="wvl-mode-access">Public access · No account required</span><a class="wvl-link secondary" href="{DEMO}" target="_self">Try the case</a></article>
<article class="wvl-component"><h3>Keep your improvement work together — My workspace</h3><p>Save your assessment and see suggested next actions. Investigate the work, draft an editable redesign, plan comparison tests and record actual outcomes, including how any benefits are retained. Return for scheduled reviews and updated guidance based on your saved records. Export review dates to your calendar and download decision documents when needed. You and your team verify the evidence and carry out the improvements.</p><span class="wvl-mode-access">Included with free Reader membership</span><a class="wvl-link secondary" href="{LIBRARY}" target="_self" data-hq-event="wvl_component_workspace">Create or open my free workspace</a></article>
<article class="wvl-component"><h3>Prepare for bigger decisions — Executive Workbench</h3><p>Build a more detailed case with financial assumptions, comparative tests, evidence and operational safeguards. Prepare material for a discussion with the people responsible for investment and release decisions.</p><span class="wvl-mode-access">Included with free Reader membership</span></article>
<article class="wvl-component"><h3>Understand what is ready and what is missing — Decision Engine</h3><p>Review your inputs against the method’s decision rules. Find unresolved questions, conditions that need attention and a recommended next step before you proceed.</p><span class="wvl-mode-access">Included with free Reader membership</span></article>
<article class="wvl-component"><h3>Get another perspective — Executive Advisory</h3><p>If you would benefit from an independent review of a business problem or an investment decision, explore the separate personal Advisory service.</p><span class="wvl-mode-access">Separate service · Subject to availability and individual approval</span><span class="wvl-mode-access">{advisory_status}</span>{advisory_cta}{studio_photo("accountability", variant="advisory")}</article>
</div></div></section>

<section class="wvl-section white" data-analytics-section="wvl-product-offer"><div class="container"><div class="wvl-registration">
<h2>Continue working on your business problem</h2>
<div class="wvl-prose"><p>Turn your next decision into practical work. Create a free private workspace to save your assessment, organize actions, assign owners and milestones, record evidence and measure the results.</p>
<p>Come back when your findings change. Compare outcomes, review your decisions and prepare documents for discussions with colleagues. Use the full Workbench when you need a more formal review.</p>
<p><strong>Free access. No payment details. No separate subscription.</strong></p></div>
<div class="wvl-actions"><a class="wvl-link" href="{LIBRARY}" target="_self" data-hq-event="wvl_offer_apply">Create my free workspace</a><a class="wvl-link secondary" href="{LIBRARY}&amp;signin=1" target="_self" data-hq-event="wvl_footer_library">Sign in to your workspace</a></div>
<p class="wvl-micro">Online saving is optional. Advisory is separate; membership does not guarantee a personal session.</p>
</div></div></section>
"""
    if view == "example":
        return f"""
<section class="wvl-section white" data-analytics-section="wvl-product-case"><div class="container wvl-case-grid">
<div class="wvl-case-copy"><h2>Explore how an AI investment decision is made</h2>
<p>Imagine a car rental operation that needs to prepare returned vehicles more quickly without compromising safety or service quality. Where should the business invest: better coordination, AI assistance or both?</p>
<p>Try changing the assumptions yourself. See how much improvement comes from redesign alone, what AI could add and why a promising financial estimate may still be insufficient to approve a release.</p>
<p>This is a fictional learning case. No registration or company information is needed.</p>
<div class="wvl-actions"><a class="wvl-link" href="{DEMO}" target="_self" data-hq-event="wvl_offer_explore">Explore the interactive case</a><a class="wvl-link secondary" href="{HANDBOOK}" target="_self">Read the user handbook</a></div></div>
<aside class="wvl-sample" aria-label="Illustrative output of the interactive assessment case"><div class="wvl-sample-head"><span>AI DECISION STUDIO / EXAMPLE OUTPUT</span><span>Illustrative scenario</span></div><div class="wvl-sample-body">
<h2>Multi-brand rental vehicle turnaround</h2><p class="wvl-micro">1,800 eligible vehicle returns per month</p>
<p class="wvl-sample-context">A fictional independent multi-brand car rental operator wants to prepare returned vehicles for their next rental sooner. Compare standardized return checklists and a shared preparation queue with AI-assisted routing and handover notes. Qualified human inspection and vehicle release remain mandatory.</p>
<div class="wvl-sample-metrics"><div><strong>480 h</strong><span>Estimated monthly handling hours released</span></div><div><strong>47.1%</strong><span>Estimated reduction in handling time</span></div></div>
<div class="wvl-barline"><span>Current operation</span><b>1,020 h</b></div><div class="wvl-track"><span class="wvl-fill" style="width:100%;background:#738398"></span></div>
<div class="wvl-barline"><span>Redesigned without AI</span><b>720 h</b></div><div class="wvl-track"><span class="wvl-fill" style="width:70.59%;background:#2d6d73"></span></div>
<div class="wvl-barline"><span>Redesigned with AI</span><b>540 h</b></div><div class="wvl-track"><span class="wvl-fill" style="width:52.94%;background:#b17b58"></span></div>
<div class="wvl-sample-note"><strong>What to examine next</strong><br>300 hours come from redesign and 180 from AI. In this simulation, the AI option still falls short of quality requirements overall and for the relevant groups, urgent escalation safeguards, and the financial conditions for adding AI. Explore which changes would affect the recommendation. Hours released do not automatically become cash savings.</div>
{HANDBOOK_IMAGE_STYLE}
{screenshot_html("experiments", screen=True)}
</div></aside>
</div></section>
"""
    if view == "questions":
        return f"""
<section class="wvl-section" data-analytics-section="wvl-product-trust"><div class="container"><span class="wvl-kicker">Before you start</span><h2>Questions about access and use</h2><div class="wvl-faq">
<details><summary>What if I do not know the answers?</summary><p>Select the ? beside each guided question for a definition, suggested source and example. Use the handbook for detailed instructions. Leave unknown figures blank, choose Not established for unresolved risk, and let the next-step guidance help you identify what to investigate.</p></details>
<details><summary>Can I use my own currency?</summary><p>Yes. Personal assessments support 20 currencies, including EUR, USD, GBP and SEK. Choose before entering financial amounts. The currency follows your draft into your verified workspace and exports; saved assessments keep their currency. No automatic exchange-rate conversion is performed. Fictional examples use SEK.</p></details>
<details><summary>What does it cost?</summary><p>The public assessments, examples and handbook are free. A free verified Reader account gives you access to your private workspace and full decision tools, without payment details or a separate subscription. Personal Advisory is separate and subject to availability. The Studio is not an enterprise process-management platform.</p></details>
<details><summary>Will I lose my assessment when I register?</summary><p>You can choose to transfer your temporary draft before requesting email verification. Sign in with the same verified email address within 24 hours, resume the draft and review it before saving your assessment and improvement plan. If the transfer expires or is unavailable, you can import a previously exported assessment (JSON file) in the workspace. Returning members can sign in instead. Nothing is saved permanently until you confirm.</p></details>
<details><summary>Does the Studio carry out the improvements for me?</summary><p>No. The Studio uses decision rules to suggest actions, possible workflow changes, tests and review priorities from your inputs. You and your colleagues verify the evidence, authorize tests, carry out the work and record actual results. The full Workbench is reserved for formal investment or release review.</p></details>
<details><summary>Do I need to share company data?</summary><p>No. Start with fictional information or information you are authorized to use that has been stripped of identifying details. You can work without a permanent save, export a copy or explicitly save an assessment to your verified account. Optional temporary transfer during registration expires after 24 hours. Do not enter confidential or personal information without authorization. See the <a href="?page=privacy" target="_self">privacy notice</a> for storage and deletion details.</p></details>
<details><summary>Is the methodology validated?</summary><p>This is version 1.0 of a proposed methodology, not an empirically validated framework or a guarantee of savings. It draws on <a href="https://www.lean.org/explore-lean/what-is-lean/">Lean practice</a>, <a href="https://asq.org/quality-resources/dmaic">DMAIC</a> and <a href="https://airc.nist.gov/airmf-resources/airmf/">NIST AI risk-management guidance</a>. The method was shaped by recurring discussions with AI peers and business leaders about a practical question: how can organizations distinguish the value of better work design from the additional value AI may bring, and establish whether those benefits are actually realized? Developed with AI assistance for Jair Ribeiro.</p></details>
</div></div></section>
"""
    return ""



# The public entry is deliberately short; deeper material is a separate view.
# The same-session router allows only these explicit public learning routes.
LEARNING_VIEWS = {
    "approach": ("The approach", "See why the Studio compares three ways of doing the same work, and how the five-stage method works."),
    "tools": ("Tools and assessment levels", "Find the right assessment level and understand what the workspace and Workbench offer."),
    "example": ("Example results", "See how a fictional rental operation compares time, costs, quality and safeguards."),
    "questions": ("Questions and limitations", "Find answers about cost, registration, data privacy, currencies and the limits of the method."),
}
GUIDE_PDF = "https://jairribeiro.com/methodology/work-value-loop/executive-guide.pdf"
ASSESS = "?page=work-value-demo&amp;view=assess"
JOURNEY_CSS = """
<style>
.site .wvl-compact-nav .wvl-journey-inner{padding:9px 0}
.site .wvl-compact-nav .wvl-journey-title,.site .wvl-compact-nav .wvl-journey-note,.site .wvl-compact-nav .wvl-journey-link small{display:none}
.site .wvl-compact-nav .wvl-journey-links{display:flex;flex-wrap:wrap;gap:6px}
.site .wvl-compact-nav .wvl-journey-link{flex:1 1 auto;min-height:44px;padding:11px 12px;text-align:center}
.site .wvl-compact-nav .wvl-journey-link[aria-current="page"]{padding:10px 11px}
.site .wvl-compact-nav .wvl-journey-link strong{font-size:13px}
.site .wvl-journey-overview .wvl-hero{padding:clamp(28px,4vw,48px) 0}
.site .wvl-journey-overview .wvl-hero h1{font-size:clamp(40px,5vw,62px)}
.site .wvl-journey-overview .wvl-hero .wvl-subtitle{margin:12px 0 16px}
.site .wvl-journey-overview .wvl-hero .wvl-lede{max-width:780px}
.site .wvl-welcome-grid{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);gap:clamp(20px,3vw,42px);align-items:center;margin-top:8px}
.site .wvl-welcome-copy .wvl-lede{margin:0 0 14px;max-width:none}
.site .wvl-welcome-copy .wvl-micro{margin-top:16px}
.site .wvl-welcome-visual{min-width:0}
.site .wvl-journey-overview .wvl-welcome-visual .wvl-editorial-photo{margin:0}
.site .wvl-journey-overview .wvl-welcome-visual .wvl-editorial-photo img{width:100%;height:auto;max-height:none;aspect-ratio:2/1;object-fit:cover}
.site .wvl-hero-guide-download{display:flex;align-items:center;justify-content:space-between;gap:14px 24px;flex-wrap:wrap;border-top:1px solid #536779;padding-top:18px;margin-top:22px}
.site .wvl-hero-guide-download>div{flex:1 1 300px;min-width:0}
.site .wvl-hero-guide-download strong{color:#f8f6f0;font-size:15px}
.site .wvl-hero-guide-download p{margin:5px 0 0;color:#c7d4df;font-size:14px;line-height:1.55}
.site .wvl-next-card--primary{border-top:3px solid #bd7953}
.site .wvl-journey-overview .wvl-next-card .wvl-kicker{margin-bottom:5px}
@media(max-width:900px),(max-device-width:900px){.site .wvl-welcome-grid{grid-template-columns:minmax(0,1fr);gap:18px}}
@media(max-width:600px),(max-device-width:600px){.site .wvl-hero-guide-download .wvl-link{width:100%}}

.site .wvl-journey-overview .wvl-actions{margin:18px 0 8px}
.site .wvl-journey-overview .wvl-section{padding:clamp(24px,3vw,40px) 0}
.site .wvl-journey-overview .wvl-section h2{font-size:clamp(28px,3.2vw,40px);margin-bottom:10px}
.site .wvl-journey-steps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin:18px 0 0;padding:0;list-style:none}
.site .wvl-journey-steps li{display:flex;align-items:flex-start;gap:12px;padding:14px 0;border-top:2px solid #bd7953;min-width:0}
.site .wvl-journey-steps li>span{font-size:13px;font-weight:800;color:#a36b48}
.site .wvl-journey-steps strong{font-size:16px;color:#142b40}
.site .wvl-journey-steps p{color:#536779;font-size:14px;margin:5px 0 0}
.site .wvl-resource-disclosure{border:1px solid #ddd7cb;padding:14px 18px;background:#fffdf9}
.site .wvl-resource-disclosure summary{cursor:pointer;font-size:16px;font-weight:750;color:#173b50;padding:4px 0}
@media(max-width:700px),(max-device-width:700px){.site .wvl-journey-steps{grid-template-columns:minmax(0,1fr);gap:4px}.site .wvl-journey-steps li{padding:10px 0;border-top:1px solid #ddd7cb}}
.site .wvl-next-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.site .wvl-next-card{min-width:0;background:#fffdf9;border:1px solid #ddd7cb;padding:clamp(18px,2.4vw,26px);display:flex;flex-direction:column;align-items:flex-start}
.site .wvl-next-card h3{font:500 24px/1.2 Georgia,serif;color:#142b40;margin:6px 0 10px}
.site .wvl-next-card p{color:#536779;font-size:15px;margin:0 0 14px}
.site .wvl-next-card .wvl-link{margin-top:auto}
.site .wvl-next-card .wvl-mode-access{margin:0 0 14px}
.site .wvl-join-compact{background:#e8eeed;border:1px solid #cfd8da;border-left:4px solid #2d6d73;padding:clamp(20px,3vw,32px)}
.site .wvl-join-compact p{max-width:800px;margin:0 0 12px;color:#425b6c;font-size:15px}
.site .wvl-join-compact .wvl-actions{margin:16px 0 8px}
.site .wvl-join-compact .wvl-micro{font-size:12px;margin:8px 0 0}
.site .wvl-resource-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:16px}
.site .wvl-resource-link{display:block;min-width:0;background:#fffdf9;border:1px solid #ddd7cb;padding:15px 16px;color:#173b50!important;text-decoration:none!important}
.site .wvl-resource-link strong{display:block;font-size:15px;margin-bottom:4px}
.site .wvl-resource-link small{display:block;color:#536779;font-size:13px;line-height:1.45}
.site .wvl-resource-link:hover{border-color:#a36b48}
.site .wvl-resource-link:focus-visible,.site .wvl-text-link:focus-visible{outline:3px solid #a36b48;outline-offset:3px}
.site .wvl-text-link{color:inherit!important;font-size:14px;font-weight:700;text-decoration:underline!important;text-underline-offset:3px}
.site .wvl-journey-overview .wvl-hero .wvl-text-link{color:#e2b894!important}
.site .wvl-learn-head{background:#0d1d2e;color:#f8f6f0;padding:24px 0;border-bottom:3px solid #c3936b}
.site .wvl-learn-head h1{font:500 clamp(31px,4vw,46px)/1.15 Georgia,serif;margin:12px 0;color:#fff}
.site .wvl-learn-head p{color:#c7d4df;font-size:16px;margin:0}
.site .wvl-learn-head .wvl-text-link{color:#e2b894!important}
.site .wvl-learn-next{padding:24px 0;background:#f6f3ed}
@media(max-width:700px),(max-device-width:700px){
.site .wvl-next-grid,.site .wvl-resource-grid{grid-template-columns:minmax(0,1fr)}
.site .wvl-compact-nav .wvl-journey-link{flex:1 1 28%;padding:8px 6px}
.site .wvl-compact-nav .wvl-journey-link[aria-current="page"]{padding:7px 5px}
.site .wvl-compact-nav .wvl-journey-link strong{font-size:12px}
.site .wvl-next-card .wvl-link{width:100%}
}
</style>
"""


def _compact_navigation(view="") -> str:
    return '<div class="wvl-compact-nav">' + studio_navigation(view if view in LEARNING_VIEWS or view == "learn" else "overview") + '</div>'


def _workspace_offer() -> str:
    return f"""
<section class="wvl-section white" data-analytics-section="wvl-product-offer"><div class="container">
<div class="wvl-join-compact">
<span class="wvl-kicker">Continue when you are ready</span>
<h2>Save your assessment and continue</h2>
<p>When you are ready to take the work further, a free Reader account gives you a private workspace. Save your assessment, organize actions, compare test results and record what changes in the operation. You can return to your work as new evidence becomes available.</p><p>Create an account now if you want to start in your workspace, or try a public assessment first and register when you are ready to save it.</p>
<div class="wvl-actions"><a class="wvl-link" href="{LIBRARY}" target="_self" data-hq-event="wvl_offer_apply">Create my free workspace</a><a class="wvl-text-link" href="{LIBRARY}&amp;signin=1" target="_self" data-hq-event="wvl_footer_library">Already registered? Sign in</a></div>
<p class="wvl-micro">Free Reader account · Email verification required · No payment details or separate subscription. You choose when to save your work.</p>
</div></div></section>"""


def _resource_links(exclude: str = "") -> str:
    entries = [
        (f"?page=work-value-loop&amp;view={key}", title, detail, f"wvl_learn_{key}")
        for key, (title, detail) in LEARNING_VIEWS.items() if key != exclude
    ]
    entries += [
        (HANDBOOK, "User handbook", "Follow step-by-step instructions, find help with individual questions and review calculation examples.", "wvl_learn_handbook"),
    ]
    if exclude != "pdf":
        entries.append((GUIDE_PDF, "Executive Guide (PDF)", "An eight-page introduction to share or read offline.", "wvl_executive_guide_pdf"))
    links = []
    for url, title, detail, event in entries:
        target = "_blank" if url == GUIDE_PDF else "_self"
        rel = ' rel="noopener noreferrer"' if url == GUIDE_PDF else ""
        links.append(
            f'<a class="wvl-resource-link" href="{url}" target="{target}"{rel} data-hq-event="{event}">'
            f'<strong>{title} <span aria-hidden="true">→</span></strong><small>{detail}</small></a>'
        )
    return "".join(links)


def work_value_loop() -> str:
    """A short public journey: understand, try, then save work with a free account."""
    import streamlit as st
    from work_value_registration import mark
    mark("visit")
    view = str(st.query_params.get("view", ""))
    opening = nav("advisory") + PRODUCT_CSS + JOURNEY_CSS + _compact_navigation(view)
    if view == "learn":
        return opening + f"""
<main class="wvl-product">
<section class="wvl-learn-head"><div class="container"><a class="wvl-text-link" href="{PRODUCT}" target="_self" data-hq-event="wvl_learn_back">← AI Decision Studio overview</a>
<h1>Learn about the Studio</h1><p>Choose the topic that helps you understand the method, the tools or your next step.</p></div></section>
<section class="wvl-section white"><div class="container"><div class="wvl-resource-grid">{_resource_links()}</div>
<div class="wvl-actions"><a class="wvl-link" href="{ASSESS}" target="_self" data-hq-event="wvl_start_assessment">Assess my business problem</a><a class="wvl-link secondary" href="{DEMO}" target="_self" data-hq-event="wvl_product_demo">Explore the interactive case</a></div></div></section>
</main>""" + footer()
    if view in LEARNING_VIEWS:
        title, detail = LEARNING_VIEWS[view]
        # Render only the selected topic: screenshot generation stays off the entry page.
        return opening + f"""
<main class="wvl-product">
<section class="wvl-learn-head"><div class="container"><a class="wvl-text-link" href="{PRODUCT}" target="_self" data-hq-event="wvl_learn_back">← AI Decision Studio overview</a>
<h1>{title}</h1><p>{detail}</p><p><a class="wvl-text-link" href="?page=work-value-loop&amp;view=learn" target="_self">All learning resources</a></p></div></section>
{_learning_content(view)}
<section class="wvl-learn-next"><div class="container"><div class="wvl-actions">
<a class="wvl-link" href="{ASSESS}" target="_self" data-hq-event="wvl_start_assessment">Assess my business problem</a>
<a class="wvl-link secondary" href="{LIBRARY}" target="_self" data-hq-event="wvl_offer_apply">Create my free workspace</a>
</div><div class="wvl-resource-grid">{_resource_links(view)}</div></div></section>
</main>""" + footer()
    return opening + f"""
<main class="wvl-product wvl-journey-overview">
<section class="wvl-hero wvl-editorial-hero" data-analytics-section="wvl-product-hero"><div class="container">
<span class="wvl-kicker">Business improvement &amp; AI decisions</span>
<h1>AI Decision Studio</h1>
<p class="wvl-subtitle">Improve how work gets done. Explore whether AI could help.</p>
<div class="wvl-welcome-grid"><div class="wvl-welcome-copy">
<p class="wvl-lede">If your team spends too much time preparing reports, responding to customers or correcting errors, you might already be considering AI. Before choosing a technology, it helps to understand what is slowing the work down and what needs to improve.</p>
<p class="wvl-lede">I am developing AI Decision Studio for business owners, managers and teams facing these decisions. It gives you a structured way to examine how work is done today, compare improvements with and without AI, and consider the potential costs, benefits and risks before deciding what to investigate further.</p>
<p class="wvl-lede">Start with the information you have. Each guided question includes help and an example. For a straightforward problem, begin with a few questions and suggested next steps. You can explore more detail if the decision involves greater cost, uncertainty or risk.</p>
<p class="wvl-micro">Free to explore · No account or technical background required to get started.</p>
</div><div class="wvl-welcome-visual">{studio_photo("methodology")}</div></div>
<div class="wvl-hero-guide-download"><div><strong>Prefer a short introduction you can read or share?</strong><p>The eight-page Executive Guide explains the approach, introduces the tools and shows what an assessment can provide.</p></div><a class="wvl-link secondary" href="{GUIDE_PDF}" target="_blank" rel="noopener noreferrer" data-hq-event="wvl_executive_guide_pdf">Download Executive Guide (PDF)</a></div>
</div></section>
<section class="wvl-section white" data-analytics-section="wvl-product-journey"><div class="container">
<span class="wvl-kicker">Choose your starting point</span>
<h2>How would you like to start?</h2>
<p class="wvl-intro">If you have a process in mind, start with your own problem. If you are new to the Studio, try the fictional case first.</p>
<div class="wvl-next-grid">
<article class="wvl-next-card wvl-next-card--primary"><span class="wvl-kicker">01 · Bring your own problem</span><h3>Assess a business process</h3><p>Describe a process that needs attention and what you want to improve. A few guided questions will give you an initial recommendation and three suggested actions. If useful, compare ways of doing the work and estimate their costs and benefits.</p><span class="wvl-mode-access">Free public assessment · No registration required</span><a class="wvl-link" href="{ASSESS}" target="_self" data-hq-event="wvl_start_assessment">Assess my business problem</a></article>
<article class="wvl-next-card"><span class="wvl-kicker">02 · Learn by experimenting</span><h3>Try a fictional business case</h3><p>Imagine a rental business that wants to prepare returned vehicles faster without compromising safety. Change assumptions about time, costs, quality and risk to see how they affect the recommendation.</p><span class="wvl-mode-access">Free public example · No account or company data needed</span><a class="wvl-link secondary" href="{DEMO}" target="_self" data-hq-event="wvl_product_demo">Explore the interactive case</a></article>
</div></div></section>
{_workspace_offer()}
<section class="wvl-section" data-analytics-section="wvl-product-resources"><div class="container">
<span class="wvl-kicker">Understand the product</span><h2>Learn more about the Studio</h2>
<p class="wvl-intro">Want to understand the method before you begin, or need help with a particular question? Choose a topic below for more detail.</p>
<div class="wvl-resource-grid">{_resource_links("pdf")}</div>
<p class="wvl-micro">The Studio supports business decisions. It cannot verify your evidence, authorize investment or guarantee results. As the project develops, feedback from people trying it is welcome.</p>
</div></section>
</main>""" + footer()

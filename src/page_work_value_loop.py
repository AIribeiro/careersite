"""Work–Value Loop product experience: public evaluation, Reader tools, optional Advisory."""
from site_components import nav, footer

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
<p class="wvl-feature-copy">Considering AI for a business process? Compare what a better workflow could achieve on its own with what AI could add. Explore a completed multi-brand rental vehicle turnaround case, challenge its assumptions and see the decision change. Then bring the complete toolkit to your own process.</p>
<div class="wvl-actions"><a class="wvl-link" href="{PRODUCT}" target="_self" data-hq-event="wvl_{origin}_product">Explore the toolkit</a><a class="wvl-link secondary" href="{DEMO}" target="_self" data-hq-event="wvl_{origin}_demo">Explore the interactive case</a><a class="wvl-link secondary" href="{HANDBOOK}" target="_self">Read the user handbook</a></div>
<p class="wvl-micro">Public example · Full toolkit included with free Reader membership</p>
</div><div class="wvl-feature-outcome">
<span>Designed for process owners and AI leaders</span><strong>One process. Three alternatives. A clearer investment decision.</strong>
<p>Compare the current operation, a redesigned workflow and an AI-enabled alternative. Optional personal advisory is separate and subject to availability.</p>
</div></div></div></section>"""


def work_value_loop() -> str:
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
        '<a class="wvl-link secondary" href="?page=advisory#advisory-membership" target="_self" data-hq-event="wvl_advisory">Discuss a process</a>'
        if available else
        '<a class="wvl-link secondary" href="?page=advisory" target="_self">View Advisory options</a>'
    )
    advisory_status = "Selective pro-bono review · Individual approval" if available else "New personal requests currently paused"
    return nav("advisory") + PRODUCT_CSS + f"""
<main class="wvl-product">
<section class="wvl-hero" data-analytics-section="wvl-product-hero"><div class="container wvl-hero-grid">
<div><span class="wvl-kicker">AI process decision toolkit · By Jair Ribeiro</span>
<p class="wvl-name">AI Decision Studio</p>
<h1>Know what AI should change before you invest in it.</h1>
<p class="wvl-lede">Take one business process. Compare the work you do today, what a better workflow could achieve and what AI might add. Build an investment decision around evidence rather than a promising pilot.</p>
<div class="wvl-actions"><a class="wvl-link" href="{DEMO}" target="_self" data-hq-event="wvl_product_demo">Explore the interactive case</a><a class="wvl-link secondary" href="{LIBRARY}" target="_self" data-hq-event="wvl_product_library">Get the complete toolkit</a><a class="wvl-link secondary" href="{HANDBOOK}" target="_self">Read the user handbook</a></div>
<p class="wvl-micro">No account needed for the example. Free Reader membership unlocks the complete toolkit.</p>
</div>
<aside class="wvl-sample" aria-label="Illustrative output of the interactive assessment case"><div class="wvl-sample-head"><span>AI DECISION STUDIO / EXAMPLE OUTPUT</span><span>Illustrative scenario</span></div><div class="wvl-sample-body">
<h2>Multi-brand rental vehicle turnaround</h2><p class="wvl-micro">1,800 eligible vehicle returns per month</p>
<p class="wvl-sample-context">A fictional independent multi-brand car rental operator wants to prepare returned vehicles for their next rental sooner. Compare standardized return checklists and a shared preparation queue with AI-assisted routing and handover notes. Qualified human inspection and vehicle release remain mandatory.</p>
<div class="wvl-sample-metrics"><div><strong>480 h</strong><span>Estimated monthly capacity released</span></div><div><strong>47.1%</strong><span>Lower handling time in this scenario</span></div></div>
<div class="wvl-barline"><span>Current operation</span><b>1,020 h</b></div><div class="wvl-track"><span class="wvl-fill" style="width:100%;background:#738398"></span></div>
<div class="wvl-barline"><span>Redesigned without AI</span><b>720 h</b></div><div class="wvl-track"><span class="wvl-fill" style="width:70.59%;background:#2d6d73"></span></div>
<div class="wvl-barline"><span>Redesigned with AI</span><b>540 h</b></div><div class="wvl-track"><span class="wvl-fill" style="width:52.94%;background:#b17b58"></span></div>
<div class="wvl-sample-note"><strong>What to examine next</strong><br>300 hours come from redesign and 180 from AI. The simulated AI option still fails overall and cohort quality, urgent escalation and incremental economic conditions. Explore how the decision changes. Capacity is not cash savings.</div>
</div></aside></div></section>

<section class="wvl-section white" data-analytics-section="wvl-product-fit"><div class="container">
<span class="wvl-kicker">The decision</span><h2>Is this the right problem for your team?</h2>
<div class="wvl-two"><div><h3>Use it when you need to</h3><ul><li>Improve a recurring workflow with queues, rework or inconsistent quality.</li><li>Assess an AI pilot or investment against a credible non-AI alternative.</li><li>Agree who owns the outcome, controls and benefits before expanding use.</li></ul></div><div><h3>What you can take into a leadership meeting</h3><p>A comparison of operating alternatives, the evidence still missing, the conditions for release and a decision to proceed, redesign, hold or stop. The toolkit processes the entered evidence and assumptions, compares alternatives and recommends the next justified decision with a prioritized action register. It does not certify performance or replace accountable approval.</p></div></div></div></section>

<section class="wvl-section" data-analytics-section="wvl-product-offer"><div class="container"><span class="wvl-kicker">Choose how to use it</span><h2>Start with an example. Continue at your own pace.</h2><p class="wvl-intro">AI Decision Studio supports three levels of involvement, depending on the decision you are facing.</p>
<div class="wvl-modes">
<article class="wvl-mode"><span class="wvl-mode-access">01 / Open access · No account</span><h3>Explore</h3><p>Get a feel for the method before committing to a full assessment.</p><ul><li>Explore all five instruments in a completed fictional assessment</li><li>Change work allocation, quality and financial assumptions</li><li>See the decision and actions respond to your scenario</li><li>Complete public user handbook, online and offline</li></ul><a class="wvl-link secondary" href="{DEMO}" target="_self" data-hq-event="wvl_offer_explore">Explore the interactive case</a></article>
<article class="wvl-mode"><span class="wvl-mode-access">02 / Free Reader membership</span><h3>Apply</h3><p>Work through a process independently or with your team.</p><ul><li>Complete user handbook and executive workbench</li><li>Five editable management instruments</li><li>Work allocation, financial scenarios and export</li><li>Private online assessments, reopened across devices</li><li>Decision engine, prioritized actions and versioned results</li><li>90-minute self-guided workshop and printable resources</li></ul><a class="wvl-link" href="{LIBRARY}" target="_self" data-hq-event="wvl_offer_apply">Get the complete toolkit</a></article>
<article class="wvl-mode"><span class="wvl-mode-access">03 / {advisory_status}</span><h3>Executive Advisory</h3><p>Bring a specific business process or AI investment decision for an independent review of the options, evidence and next steps.</p><ul><li>Describe one business process and its decision</li><li>Review the options and evidence gaps together if selected</li><li>Agree scope, information boundaries and the next step</li></ul>{advisory_cta}</article>
</div><p class="wvl-micro">No payment or separate subscription is required for the Reader toolkit. Advisory is a distinct, selective service; membership does not guarantee a personal session.</p></div></section>

<section class="wvl-section white" data-analytics-section="wvl-product-method"><div class="container"><span class="wvl-kicker">The Work–Value Loop methodology</span><h2>Five stages, five working instruments.</h2><p class="wvl-intro">A business owner should be able to explain why an intervention is needed, how the process will operate and what evidence justifies the next commitment.</p><div class="wvl-stages">{cards}</div>
<p class="wvl-note"><strong>At every decision gate:</strong> proceed, redesign, hold or stop. Governance, data stewardship and workforce participation apply throughout. New evidence may reopen an earlier stage.</p>
<div class="wvl-actions"><a class="wvl-link secondary" href="?page=thinking&amp;article=redesigning-work-before-investing-in-enterprise-ai" target="_self">Read the thinking behind the method</a><a class="wvl-link secondary" href="/methodology/work-value-loop/decision-map" target="_self">View the executive decision map</a></div></div></section>

<section class="wvl-section" data-analytics-section="wvl-product-trust"><div class="container"><span class="wvl-kicker">Before you start</span><h2>Questions about access and use</h2><div class="wvl-faq">
<details><summary>Is this a software subscription or a consulting engagement?</summary><p>AI Decision Studio is a self-guided decision toolkit built on the proposed Enterprise AI Work–Value Loop methodology. You can try the example publicly, use the complete toolkit with a free Reader account, and separately explore selective personal Advisory. It is not a hosted enterprise process-management platform.</p></details>
<details><summary>Do I need to share company data?</summary><p>No. Use hypothetical figures in the public example. The example runs in the current app session. The member workbench can export JSON, save a local copy and, when you explicitly choose Save online, keep private named assessments under your verified Reader account so you can reopen them on another device. Online saving is optional. Do not enter confidential or personal information without authorization. See the portfolio privacy notice for storage and deletion details. Individual Advisory requests follow the existing privacy and approval rules.</p></details>
<details><summary>Is the methodology validated?</summary><p>This is version 1.0 of a proposed methodology, not an empirically validated framework or a guarantee of savings. It draws on <a href="https://www.lean.org/explore-lean/what-is-lean/">Lean practice</a>, <a href="https://asq.org/quality-resources/dmaic">DMAIC</a> and <a href="https://airc.nist.gov/airmf-resources/airmf/">NIST AI risk-management guidance</a>. Development was prompted by a LinkedIn discussion by Sergei Krasulya about engineering process redesign. Developed with AI assistance for Jair Ribeiro.</p></details>
</div><div class="wvl-actions"><a class="wvl-link" href="{DEMO}" target="_self" data-hq-event="wvl_footer_demo">Explore the interactive case</a><a class="wvl-link secondary" href="{LIBRARY}" target="_self" data-hq-event="wvl_footer_library">Open the Reader toolkit</a></div></div></section>
</main>""" + footer()

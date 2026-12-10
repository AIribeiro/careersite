"""Public educational methodology page; does not change Advisory membership."""
from site_components import nav, footer

def work_value_loop() -> str:
    stages = [
        ("01", "Frame the outcome", "What outcome justifies changing this work?", "Business Value Contract"),
        ("02", "Diagnose the system", "What actually limits the performance of this system?", "Process Evidence Map"),
        ("03", "Reconstruct the work", "How should people, rules and intelligence share the work?", "Future-State Work Architecture"),
        ("04", "Prove the operation", "Can this process perform and recover under real conditions?", "Operational Assurance Case"),
        ("05", "Realize the value", "Who captures the benefit, and can it be sustained?", "Value Realization Ledger"),
    ]
    cards = "".join(
        f'<article class="wvl-card"><small>{number}</small><h3>{name}</h3><p>{question}</p><strong>{artifact}</strong></article>'
        for number, name, question, artifact in stages
    )
    return nav("advisory") + """
<style>
.site .wvl{background:#f6f3ed;color:#142032}
.site .wvl-hero{background:#0c1728;color:#faf7f0;padding:72px 0 62px;border-bottom:3px solid #d69b75}
.site .wvl-hero h1{font:500 clamp(42px,6vw,76px)/1.07 Georgia,serif;letter-spacing:-.03em;max-width:980px;margin:12px 0 22px}
.site .wvl-hero p{font-size:clamp(16px,2vw,21px);line-height:1.6;color:#c5ced9;max-width:850px}
.site .wvl-kicker{color:#d69b75;font-size:11px;font-weight:800;letter-spacing:.16em;text-transform:uppercase}
.site .wvl-section{padding:55px 0}
.site .wvl-section h2{font:500 clamp(30px,4vw,47px)/1.12 Georgia,serif;margin:0 0 20px}
.site .wvl-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:13px;margin:26px 0}
.site .wvl-card{padding:23px 18px;background:#fffefa;border:1px solid #e0d9ce;border-top:3px solid #bd7953;min-width:0}
.site .wvl-card small{color:#9e5e37;font-weight:800;letter-spacing:.08em}
.site .wvl-card h3{font:500 25px/1.2 Georgia,serif;margin:13px 0}
.site .wvl-card p{color:#536276;font-size:14px;line-height:1.65}
.site .wvl-card strong{display:block;color:#203952;font-size:12px;line-height:1.6;margin-top:18px}
.site .wvl-note{background:#fffefa;border-left:3px solid #bd7953;padding:18px 22px;line-height:1.7}
.site .wvl-actions{display:flex;flex-wrap:wrap;gap:12px;margin:25px 0}
.site .wvl-link{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:12px 20px;background:#17324b;color:#fffaf5!important;text-decoration:none!important;font-size:13px;font-weight:800}
.site .wvl-hero .wvl-link{background:#d69b75;color:#142032!important}
.site .wvl-copy{color:#536276;font-size:16px;line-height:1.75;max-width:900px}
@media(max-width:1050px){.site .wvl-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:620px){.site .wvl-grid{grid-template-columns:1fr}.site .wvl-hero{padding:50px 0}.site .wvl-section{padding:38px 0}}
</style>
<main class="wvl">
<section class="wvl-hero"><div class="container">
<p class="wvl-kicker">Jair Ribeiro · Public methodology · v1.0</p>
<h1>The Enterprise AI Work–Value Loop</h1>
<p>A practical methodology for redesigning work, governing intelligence and realizing business value. Start with the outcome, understand the system, compare alternatives, prove the operating conditions and retain the benefit.</p>
<div class="wvl-actions"><a class="wvl-link" href="?page=readers&amp;methodology=work-value-loop" target="_self">Access the full toolkit · Free registration</a><a class="wvl-link" href="/methodology/work-value-loop/demo" target="_self">Try the public demonstration</a></div>
</div></section>
<section class="wvl-section"><div class="container"><h2>Five stages, five management instruments</h2>
""" + '<div class="wvl-grid">' + cards + '</div>' + """
<p class="wvl-note"><strong>Every gate:</strong> proceed, redesign, hold or stop. Evidence, mandatory controls, human accountability and data stewardship operate across all five stages. New evidence can reopen any stage.</p>
</div></section>
<section class="wvl-section"><div class="container"><h2>One process. Three alternatives.</h2><p class="wvl-copy">Compare the existing workflow, the redesigned workflow without AI, and the redesigned workflow with AI where justified. Test quality, time, cost and risk against comparable cases. Separate released capacity from economic benefit; identify who owns the benefit, how it will be captured and which costs remain.</p><div class="wvl-actions"><a class="wvl-link" href="/methodology/work-value-loop/decision-map" target="_self">Explore the executive decision map</a><a class="wvl-link" href="?page=thinking&amp;article=redesigning-work-before-investing-in-enterprise-ai" target="_self">Read the Thinking article</a></div></div></section>
<section class="wvl-section"><div class="container"><h2>Illustrative example: warranty claims</h2><p class="wvl-copy">For 1,000 comparable monthly claims, reducing average handling time from 30 to 20 minutes through process redesign and then from 20 to 12 minutes with AI releases an estimated 300 hours per month: roughly 167 from redesign and 133 from AI. The figures are hypothetical, not observed savings. Use the public demonstration to explore the assumptions; the registered-reader workbench adds costs, capture, risk and investment decisions.</p><div class="wvl-actions"><a class="wvl-link" href="/methodology/work-value-loop/demo" target="_self">Try the capacity demonstration</a></div></div></section><section class="wvl-section"><div class="container"><h2>Apply the methodology</h2><p class="wvl-copy">Free Reader membership includes the complete methodology guide, five working instruments, Work Allocation Matrix, advanced financial calculator, executive workbench, self-guided workshop, export tools and downloadable A4 resources. The public demonstration illustrates capacity release only. Individual pro-bono advice remains subject to the existing Advisory request and availability rules.</p><div class="wvl-actions"><a class="wvl-link" href="?page=readers&amp;methodology=work-value-loop" target="_self">Register for free or sign in</a><a class="wvl-link" href="?page=advisory" target="_self">Explore Advisory</a></div></div></section>
<section class="wvl-section"><div class="container"><h2>Intellectual foundations</h2><p class="wvl-copy">The proposed framework draws on <a href="https://www.lean.org/explore-lean/what-is-lean/">Lean practice</a>, <a href="https://asq.org/quality-resources/dmaic">DMAIC</a> and <a href="https://airc.nist.gov/airmf-resources/airmf/">NIST AI risk-management guidance</a>. Development was prompted by a LinkedIn discussion by Sergei Krasulya about engineering process redesign. Developed with AI assistance for Jair Ribeiro; formal empirical validation remains pending.</p></div></section></main>
""" + footer()

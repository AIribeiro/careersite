"""Work–Value Loop product experience: public evaluation, Reader tools, optional Advisory."""
from site_components import nav, footer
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
<p class="wvl-feature-copy">Have a business process that needs to work better? Start with a public assessment and get practical next steps, with help and examples beside each question. Compare process redesign with and without AI in your chosen currency. Create a free private workspace to investigate the work, develop and test improvements, record evidence and review results. Use the full Workbench only when the decision requires formal review.</p>
<div class="wvl-actions"><a class="wvl-link" href="{PRODUCT}" target="_self" data-hq-event="wvl_{origin}_product">Explore AI Decision Studio</a><a class="wvl-link secondary" href="?page=work-value-demo&amp;view=assess" target="_self" data-hq-event="wvl_{origin}_assess">Assess my business problem</a><a class="wvl-link secondary" href="{DEMO}" target="_self" data-hq-event="wvl_{origin}_demo">Explore the interactive case</a><a class="wvl-link secondary" href="{HANDBOOK}" target="_self">Read the user handbook</a></div>
<p class="wvl-micro">Public assessment, examples and handbook · Private workspace included with free Reader membership</p>
</div><div class="wvl-feature-outcome">
<span>Designed for process owners and AI leaders</span><strong>One process. Three alternatives. A clearer next decision.</strong>
<p>Compare the current operation, redesign without AI and the same redesigned process with AI. No Advisory approval is needed to use the Studio. Optional personal Advisory is separate and subject to availability.</p>
</div></div></div></section>"""


JOURNEY_CSS = """
<style>
.site .wvl-product.wvl-journey-product{background:#f6f3ed}
.site .wvl-journey-product > section > .container{width:calc(100% - clamp(32px,6vw,88px));max-width:1120px;margin-inline:auto}
.site .wvl-journey-product .wvl-hero{padding:clamp(28px,5vw,58px) 0}
.site .wvl-journey-product .wvl-hero h1{max-width:800px;font-size:clamp(38px,5.1vw,64px)}
.site .wvl-journey-product .wvl-hero .wvl-subtitle{max-width:820px;margin:12px 0 16px}
.site .wvl-journey-product .wvl-hero .wvl-lede{max-width:720px;margin:0 0 16px;font-weight:400}
.site .wvl-journey-product .wvl-hero .wvl-actions{margin:22px 0 12px}
.site .wvl-journey-product .wvl-hero .wvl-micro{max-width:780px}
.site .wvl-journey-product .wvl-hero a.wvl-inline{color:#e2b894!important;text-decoration:underline;text-underline-offset:3px}
.site .wvl-entry-title{font:500 clamp(26px,3vw,36px)/1.2 Georgia,serif;color:#142b40;margin:0 0 6px}
.site .wvl-entry-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:20px 0 0}
.site .wvl-entry-card{display:flex;flex-direction:column;min-width:0;padding:20px;border:1px solid #ddd7cb;border-top:3px solid #a36b48;background:#fffdf9;color:#142b40!important;text-decoration:none!important;transition:border-color .15s,background .15s}
.site .wvl-entry-card:hover{border-color:#a36b48;background:#faf5eb}
.site .wvl-entry-card:focus-visible,.site .wvl-resource-link:focus-visible,.site .wvl-crumb a:focus-visible{outline:3px solid #a36b48;outline-offset:3px}
.site .wvl-entry-card small{color:#915c3a;font:750 11px/1.5 Arial,sans-serif;letter-spacing:.06em;text-transform:uppercase}
.site .wvl-entry-card h3{font:500 24px/1.18 Georgia,serif;color:#142b40;margin:10px 0}
.site .wvl-entry-card p{color:#536779;font-size:15px;line-height:1.55;margin:0 0 16px}
.site .wvl-entry-card strong{font-size:13px;color:#193b50;margin-top:auto}
.site .wvl-resource-row{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;margin-top:22px;padding-top:16px;border-top:1px solid #ddd7cb}
.site .wvl-resource-row > span{font-size:12px;font-weight:750;color:#536779}
.site .wvl-resource-link{font:650 13px/1.5 Arial,sans-serif;color:#193b50!important;text-decoration:underline!important;text-underline-offset:3px;overflow-wrap:anywhere;padding:8px 0}
.site .wvl-crumb{display:flex;flex-wrap:wrap;align-items:center;gap:8px 16px;padding:12px 0;color:#536779;font-size:13px;line-height:1.5}
.site .wvl-crumb a{color:#193b50!important;font-weight:700;text-decoration:underline!important;text-underline-offset:3px}
.site .wvl-crumb .wvl-crumb-current{overflow-wrap:anywhere}
.site .wvl-journey-product .wvl-detail-hero{padding:clamp(25px,4vw,40px) 0;border-bottom:1px solid #ddd7cb}
.site .wvl-detail-hero h1{font:500 clamp(32px,4.2vw,48px)/1.12 Georgia,serif;color:#142b40;margin:0 0 14px}
.site .wvl-detail-hero p{font-size:17px;color:#536779;max-width:780px;margin:0}
.site .wvl-journey-product .wvl-detail-next{padding:clamp(24px,4vw,38px) 0}
.site .wvl-detail-next .wvl-registration{padding:clamp(20px,3vw,32px)}
.site .wvl-detail-next h2{font-size:clamp(25px,3vw,34px)}
.site .wvl-detail-next p{margin:0;color:#536779}
.site .wvl-journey-product .wvl-components{grid-template-columns:repeat(2,minmax(0,1fr))}
.site .wvl-journey-product .wvl-stages{grid-template-columns:repeat(5,minmax(0,1fr))}
.site .wvl-journey-product .wvl-alternatives{grid-template-columns:repeat(3,minmax(0,1fr))}
.site .wvl-journey-product .wvl-case-grid{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
.site .wvl-journey-product .wvl-detail-photo{max-width:680px;margin:20px 0 0}
@media(max-width:900px),(max-device-width:900px){
.site .wvl-entry-grid,.site .wvl-journey-product .wvl-case-grid,.site .wvl-journey-product .wvl-alternatives{grid-template-columns:1fr}
.site .wvl-journey-product .wvl-stages{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media(max-width:600px),(max-device-width:600px){
.site .wvl-journey-product > section > .container{width:calc(100% - 28px)}
.site .wvl-journey-product .wvl-components,.site .wvl-journey-product .wvl-stages{grid-template-columns:1fr}
.site .wvl-entry-card{padding:17px}
.site .wvl-journey-product .wvl-hero .wvl-actions .wvl-link,.site .wvl-detail-next .wvl-link{width:100%;box-sizing:border-box}
.site .wvl-resource-row{gap:4px 12px}
}
</style>
"""
EXECUTIVE_GUIDE = "https://1drv.ms/b/c/01986e4d6d9ffda8/IQCxFQEieXMGR5AxNWfkMCXcASwTLHG6130-SP9lSctP1yY"
JOURNEY_VIEWS = {
    "approach": ("Understand the approach", "Learn how the Studio compares process improvements before you decide where AI might help."),
    "assessment": ("Choose an assessment", "Start with what you know. Choose more detail only when the decision requires it."),
    "case-preview": ("Explore a business example", "Use a fictional case to understand the choices before bringing your own business problem."),
    "tools": ("Explore the tools", "See which tools are public and what is included in your free workspace."),
    "access": ("Access and questions", "Understand free membership, privacy, how to save work and the limitations of the method."),
}
def _journey_url(view: str) -> str:
    return PRODUCT if not view else PRODUCT + "&amp;view=" + view

def _entry_card(view: str, eyebrow: str, heading: str, description: str, action: str) -> str:
    return f'<a class="wvl-entry-card" href="{_journey_url(view)}" target="_self" data-hq-event="wvl_entry_{view}"><small>{eyebrow}</small><h3>{heading}</h3><p>{description}</p><strong>{action} →</strong></a>'

def _resource_links() -> str:
    return f"""<div class="wvl-resource-row" aria-label="Studio resources"><span>Resources</span>
<a class="wvl-link secondary wvl-download-guide" href="{EXECUTIVE_GUIDE}" target="_blank" rel="noopener noreferrer" data-hq-event="wvl_executive_guide_pdf">Download Executive Guide (PDF)</a>
<a class="wvl-resource-link" href="{HANDBOOK}" target="_self" data-hq-event="wvl_entry_handbook">User handbook</a>
<a class="wvl-resource-link" href="{_journey_url('tools')}" target="_self" data-hq-event="wvl_entry_tools">Explore all tools</a>
<a class="wvl-resource-link" href="{_journey_url('access')}" target="_self" data-hq-event="wvl_entry_access">Access &amp; FAQs</a></div>"""

def _journey_next(view: str) -> str:
    next_views = {
        "approach": ("case-preview", "See a practical example"),
        "case-preview": ("assessment", "Choose an assessment"),
        "assessment": ("tools", "Explore the workspace tools"),
        "tools": ("access", "Understand access and privacy"),
        "access": ("assessment", "Choose an assessment"),
    }
    destination, label = next_views[view]
    return f"""<section class="wvl-section white wvl-detail-next" data-analytics-section="wvl-journey-next"><div class="container"><div class="wvl-registration">
<h2>Continue with your own business problem</h2><p>Use a free verified Reader account to save an assessment, organize improvements and return to your work. You can also keep exploring without an account.</p>
<div class="wvl-actions"><a class="wvl-link" href="{LIBRARY}" target="_self" data-hq-event="wvl_offer_apply">Create my free workspace</a><a class="wvl-link secondary" href="{_journey_url(destination)}" target="_self" data-hq-event="wvl_continue_{destination}">{label}</a><a class="wvl-link secondary" href="{PRODUCT}" target="_self">Back to Studio</a></div>
<p class="wvl-micro">Free Reader membership · No payment details · <a href="{LIBRARY}&amp;signin=1" target="_self">Already registered? Sign in</a></p></div></div></section>"""

def _welcome_content() -> str:
    return f"""
<section class="wvl-hero wvl-editorial-hero" data-analytics-section="wvl-product-hero"><div class="container">
<span class="wvl-kicker">Business improvement &amp; AI decisions</span>
<h1>AI Decision Studio</h1>
<p class="wvl-subtitle">Explore where AI could help your business.</p>
<p class="wvl-lede">Have a process that takes too long, costs too much or produces inconsistent results? Compare ways to improve it, with and without AI, before committing resources. Start with what you know.</p>
<div class="wvl-actions"><a class="wvl-link" href="{LIBRARY}" target="_self" data-hq-event="wvl_offer_apply">Create my free workspace</a><a class="wvl-link secondary" href="?page=work-value-demo&amp;view=assess" target="_self" data-hq-event="wvl_start_assessment">Try a public assessment</a></div>
<p class="wvl-micro">Free Reader membership lets you save assessments and return to your work. No payment details. <a class="wvl-inline" href="{LIBRARY}&amp;signin=1" target="_self" data-hq-event="wvl_footer_library">Already registered? Sign in</a></p>
</div></section>
<section class="wvl-section" data-analytics-section="wvl-journey-entry"><div class="container">
<h2 class="wvl-entry-title">Where would you like to start?</h2>
<p class="wvl-intro" style="margin-bottom:0">Explore at your own pace. No account is needed to learn or try the public tools.</p>
<div class="wvl-entry-grid">
{_entry_card("approach", "Understand", "How does it work?", "Learn why process design matters and how to compare alternatives.", "Explore the approach")}
{_entry_card("case-preview", "Experiment", "See a business example", "Follow a fictional operation and explore how an investment decision changes.", "Explore the case")}
{_entry_card("assessment", "Apply", "Assess your own process", "Find the right level of assessment for your problem.", "Choose an assessment")}
</div>
{_resource_links()}
</div></section>
"""

def _detail_header(view: str) -> str:
    title, description = JOURNEY_VIEWS[view]
    return f"""<section class="wvl-detail-hero" data-analytics-section="wvl-journey-{view}"><div class="container">
<nav class="wvl-crumb" aria-label="Studio journey"><a href="{PRODUCT}" target="_self" data-hq-event="wvl_back_overview">AI Decision Studio</a><span aria-hidden="true">/</span><span class="wvl-crumb-current" aria-current="page">{title}</span></nav>
<h1>{title}</h1><p>{description}</p></div></section>"""

def work_value_loop(view: str | None = None) -> str:
    """A short entry point with separately rendered learning routes."""
    from work_value_registration import mark
    mark("visit")
    if view is None:
        import streamlit as st
        view = str(st.query_params.get("view", ""))
    view = view if view in JOURNEY_VIEWS else ""
    if not view:
        content = _welcome_content()
    elif view == "approach":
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
        content = f"""
<section class="wvl-section white" data-analytics-section="wvl-product-context"><div class="container"><h2>From a business problem to a decision you can act on</h2><div class="wvl-prose"><p>For business owners, operational teams and AI leaders who need to improve a process, assess an existing initiative or decide what deserves investment. Start with the information you have; the Studio helps you identify what you still need to learn.</p></div><div class="wvl-detail-photo">{studio_photo("methodology")}</div></div></section>
<section class="wvl-section white" data-analytics-section="wvl-product-fit"><div class="container">
<h2>Why this approach matters</h2>
<div class="wvl-prose"><p>Saving time on a task does not always improve the business. Waiting, rework and approval bottlenecks may remain, while AI introduces new costs and responsibilities.</p>
<p>The Studio helps you avoid investing in the wrong solution. Find out what can be improved with the resources you already have, what AI could contribute beyond that, and how you would measure the benefit in practice.</p>
<p>Use the findings to have a clearer conversation with process owners, finance, technology and governance teams before you commit time or money.</p></div>
</div></section>
<section class="wvl-section" data-analytics-section="wvl-product-alternatives"><div class="container">
<h2>What you can do with AI Decision Studio</h2>
<p class="wvl-intro">Compare three ways of doing the same work, rather than assuming AI is the answer. You can apply the comparison to a new idea or an initiative already under way.</p>
<div class="wvl-alternatives">
<article class="wvl-alternative"><small>A</small><h3>Understand how work happens today</h3><p>Use suggested measurements and evidence sources to investigate delays, costs, quality and required controls. Establish a baseline from your own observations.</p></article>
<article class="wvl-alternative"><small>B</small><h3>Improve the process without AI</h3><p>Prepare an editable candidate workflow. Examine where work can be simplified, standardized or supported by existing tools; validate any proposed removal of activities and controls.</p></article>
<article class="wvl-alternative"><small>C</small><h3>Assess what AI adds</h3><p>Prepare a comparison of the additional AI contribution beyond process redesign, including costs, human oversight and risks. Use estimates and authorized tests to inform your decision.</p></article>
</div>
<div class="wvl-prose"><p>Leave with a clearer recommendation, practical actions and a record of the assumptions and evidence behind them. Create a private improvement plan to track responsibilities, tests and actual results.</p>
<p>The Decision Engine helps you identify your next decision and unresolved conditions. It cannot independently verify your evidence or replace the judgment of those accountable for the business decision.</p></div>
</div></section>
<section class="wvl-section white" data-analytics-section="wvl-product-method"><div class="container"><span class="wvl-kicker">The Work–Value Loop methodology</span><h2>A practical method behind every decision</h2><p class="wvl-intro">The Studio is based on the Enterprise AI Work–Value Loop. Its five stages help you move from understanding the problem to testing an improvement and measuring the results. Use the complete instruments when the decision requires them, not for every everyday task.</p><div class="wvl-stages">{cards}</div>
<p class="wvl-note"><strong>At every decision gate:</strong> proceed, redesign, hold or stop. Governance, data stewardship and workforce participation apply throughout. New evidence may reopen an earlier stage.</p>
<div class="wvl-actions"><a class="wvl-link secondary" href="?page=thinking&amp;article=redesigning-work-before-investing-in-enterprise-ai" target="_self">Read the thinking behind the method</a><a class="wvl-link secondary" href="/methodology/work-value-loop/decision-map" target="_self">View the executive decision map</a></div></div></section>
"""
    elif view == "assessment":
        content = f"""
<section class="wvl-section" data-analytics-section="wvl-assessment-context"><div class="container"><p class="wvl-intro">Start with a few questions and get practical next steps. You do not need all the answers: use the ? beside each field for guidance and a practical example. When you are ready, save your assessment as an improvement plan, develop a better workflow, prepare comparison tests and record what actually changes. For larger investments, use the full decision tools to prepare a case your colleagues can examine and challenge.</p><div class="wvl-actions"><a class="wvl-link" href="?page=work-value-demo&amp;view=assess" target="_self" data-hq-event="wvl_start_assessment">Assess my business problem</a><a class="wvl-link secondary" href="{HANDBOOK}" target="_self">Read the user handbook</a></div><p class="wvl-micro">Start free · No account or technical background required for the public assessment · A verified free Reader account is needed to save online.</p></div></section>
<section class="wvl-section white" data-analytics-section="wvl-product-depth"><div class="container"><h2>Start simply. Go deeper only when needed.</h2><p class="wvl-intro">Choose the business problem and outcome you want to improve. The Studio recommends a level of assessment based on the scope, risk and decision ahead, so you do not have to work through unnecessary detail.</p><div class="wvl-alternatives"><article class="wvl-alternative"><small>01</small><h3>Quick assessment</h3><p>Identify what to investigate and get three practical next actions based on your answers. Ideal for an everyday problem or an early idea.</p></article><article class="wvl-alternative"><small>02</small><h3>Business assessment</h3><p>Compare process improvements with and without AI. Estimate time, costs and potential benefits, and identify what you need to test before committing resources.</p></article><article class="wvl-alternative"><small>03</small><h3>Enterprise assessment</h3><p>Prepare a defensible investment or release decision with structured evidence, financial estimates, operational controls and the full Decision Engine. Use this depth when the consequences warrant it.</p></article></div>{HANDBOOK_IMAGE_STYLE}{screenshot_html("quick", screen=True)}<div class="wvl-actions"><a class="wvl-link" href="?page=work-value-demo&amp;view=assess" target="_self">Start an assessment</a></div></div></section>
"""
    elif view == "case-preview":
        content = f"""
<section class="wvl-section white" data-analytics-section="wvl-product-case"><div class="container wvl-case-grid">
<div class="wvl-case-copy"><h2>Explore how an AI investment decision is made</h2>
<p>Imagine a car rental operation that needs to prepare returned vehicles more quickly without compromising safety or service quality. Where should the business invest: better coordination, AI assistance or both?</p>
<p>Try changing the assumptions yourself. See how much improvement comes from redesign alone, what AI could add and why a promising financial estimate may still be insufficient to approve a release.</p>
<p>This is a fictional learning case. No registration or company information is needed.</p>
<div class="wvl-actions"><a class="wvl-link" href="{DEMO}" target="_self" data-hq-event="wvl_offer_explore">Explore the interactive case</a><a class="wvl-link secondary" href="{HANDBOOK}" target="_self">Read the user handbook</a></div></div>
<aside class="wvl-sample" aria-label="Illustrative output of the interactive assessment case"><div class="wvl-sample-head"><span>AI DECISION STUDIO / EXAMPLE OUTPUT</span><span>Illustrative scenario</span></div><div class="wvl-sample-body">
<h2>Multi-brand rental vehicle turnaround</h2><p class="wvl-micro">1,800 eligible vehicle returns per month</p>
<p class="wvl-sample-context">A fictional independent multi-brand car rental operator wants to prepare returned vehicles for their next rental sooner. Compare standardized return checklists and a shared preparation queue with AI-assisted routing and handover notes. Qualified human inspection and vehicle release remain mandatory.</p>
<div class="wvl-sample-metrics"><div><strong>480 h</strong><span>Estimated monthly capacity released</span></div><div><strong>47.1%</strong><span>Lower handling time in this scenario</span></div></div>
<div class="wvl-barline"><span>Current operation</span><b>1,020 h</b></div><div class="wvl-track"><span class="wvl-fill" style="width:100%;background:#738398"></span></div>
<div class="wvl-barline"><span>Redesigned without AI</span><b>720 h</b></div><div class="wvl-track"><span class="wvl-fill" style="width:70.59%;background:#2d6d73"></span></div>
<div class="wvl-barline"><span>Redesigned with AI</span><b>540 h</b></div><div class="wvl-track"><span class="wvl-fill" style="width:52.94%;background:#b17b58"></span></div>
<div class="wvl-sample-note"><strong>What to examine next</strong><br>300 hours come from redesign and 180 from AI. The simulated AI option still fails overall and cohort quality, urgent escalation and incremental economic conditions. Explore how the decision changes. Capacity is not cash savings.</div>
{HANDBOOK_IMAGE_STYLE}
{screenshot_html("experiments", screen=True)}
</div></aside>
</div></section>
"""
    elif view == "tools":
        # Availability is owned by the existing Advisory catalogue, not this product page.
        from advisory_service_visibility import service_enabled
        available = service_enabled("requests")
        advisory_cta = (
            '<a class="wvl-link secondary" href="?page=advisory-access&amp;view=requests" target="_self" data-hq-event="wvl_advisory">Request an Executive Advisory review</a>'
            if available else
            '<a class="wvl-link secondary" href="?page=advisory" target="_self">View Advisory options</a>'
        )
        advisory_status = "Selective pro-bono review · Individual approval" if available else "New personal requests currently paused"
        content = f"""
<section class="wvl-section" data-analytics-section="wvl-product-components"><div class="container"><h2>Tools to help you get the work done</h2><p class="wvl-intro">Choose the tool that matches where you are today. Start publicly, then use your free workspace to keep the work together as it develops.</p>
<div class="wvl-components">
<article class="wvl-component"><h3>Get practical next steps — Guided assessment</h3><p>Describe the process and the outcome you want. Get preliminary guidance, suggested actions and, when useful, a comparison of estimated costs and benefits. Every guided input has a ? tip with instructions and an example. Choose from 20 assessment currencies, including EUR, USD, GBP and SEK.</p><span class="wvl-mode-access">Public access · No account required</span><a class="wvl-link secondary" href="?page=work-value-demo&amp;view=assess" target="_self">Start an assessment</a></article>
<article class="wvl-component"><h3>Learn at your own pace — User Handbook</h3><p>Follow practical guidance for each step, understand what evidence to collect and learn how to interpret the recommendations. Use the illustrated handbook as a reference while you work, with field-by-field instructions, calculation examples and help interpreting results.</p><span class="wvl-mode-access">Public access · No account required</span><a class="wvl-link secondary" href="{HANDBOOK}" target="_self">Read the handbook</a></article>
<article class="wvl-component"><h3>Learn by experimenting — Interactive Case Lab</h3><p>Try a fictional business case before using your own information. Change assumptions about time, costs, quality and controls and see how the decision changes.</p><span class="wvl-mode-access">Public access · No account required</span><a class="wvl-link secondary" href="{DEMO}" target="_self">Try the case</a></article>
<article class="wvl-component"><h3>Keep your improvement work together — My workspace</h3><p>Save your own assessment and get guidance on your next activity. Investigate the work, prepare an editable redesign, develop comparison tests and record observed outcomes and economic capture. Return for due reviews and updated guidance based on saved records. Export calendar review dates and download decision documents when needed. The Studio does not independently verify observations or execute improvements.</p><span class="wvl-mode-access">Included with free Reader membership</span><a class="wvl-link secondary" href="{LIBRARY}" target="_self" data-hq-event="wvl_component_workspace">Create or open my free workspace</a></article>
<article class="wvl-component"><h3>Prepare for bigger decisions — Executive Workbench</h3><p>Build a more detailed case with financial assumptions, comparative tests, evidence and operational safeguards. Prepare material for a discussion with the people responsible for investment and release decisions.</p><span class="wvl-mode-access">Included with free Reader membership</span></article>
<article class="wvl-component"><h3>Understand what is ready and what is missing — Decision Engine</h3><p>Review your inputs against the method’s decision rules. Find unresolved questions, conditions that need attention and a recommended next step before you proceed.</p><span class="wvl-mode-access">Included with free Reader membership</span></article>
<article class="wvl-component"><h3>Get another perspective — Executive Advisory</h3><p>If you would benefit from an independent review of a business problem or an investment decision, explore the separate personal Advisory service.</p><span class="wvl-mode-access">Separate service · Subject to availability and individual approval</span><span class="wvl-mode-access">{advisory_status}</span>{advisory_cta}{studio_photo("accountability", variant="advisory")}</article>
</div></div></section>
"""
    else:  # access
        content = f"""
<section class="wvl-section" data-analytics-section="wvl-product-trust"><div class="container"><span class="wvl-kicker">Before you start</span><h2>Questions about access and use</h2><div class="wvl-faq">
<details><summary>What if I do not know the answers?</summary><p>Select the ? beside each guided question for a definition, suggested source and example. Use the handbook for detailed instructions. Leave unknown figures blank, choose Not established for unresolved risk, and let the next-step guidance help you identify what to investigate.</p></details>
<details><summary>Can I use my own currency?</summary><p>Yes. Personal assessments support 20 currencies, including EUR, USD, GBP and SEK. Choose before entering financial amounts. The currency follows your draft into your verified workspace and exports; saved assessments keep their currency. No automatic exchange-rate conversion is performed. Fictional examples use SEK.</p></details>
<details><summary>What does it cost?</summary><p>The public assessments, examples and handbook are free. A free verified Reader account gives you access to your private workspace and full decision tools, without payment details or a separate subscription. Personal Advisory is separate and subject to availability. The Studio is not an enterprise process-management platform.</p></details>
<details><summary>Will I lose my assessment when I register?</summary><p>Choose optional temporary draft transfer before requesting email verification. After signing in with the same verified email, resume the draft within 24 hours and review it before explicitly saving your assessment and improvement plan. If transfer is unavailable or expires, import your exported guided JSON in the member Guided assessment. Returning members can sign in instead. No permanent save happens automatically.</p></details>
<details><summary>Does the Studio carry out the improvements for me?</summary><p>No. Its rule-based guidance suggests actions, candidate workflow changes, tests and review priorities from your saved inputs. You and your colleagues verify the evidence, authorize tests, carry out the work and record actual results. The full Workbench is reserved for formal investment or release review.</p></details>
<details><summary>Do I need to share company data?</summary><p>No. Start with hypothetical or authorized de-identified information. You can work without a permanent save, export a copy or explicitly save an assessment to your verified account. Optional temporary transfer during registration expires after 24 hours. Do not enter confidential or personal information without authorization. See the <a href="?page=privacy" target="_self">privacy notice</a> for storage and deletion details.</p></details>
<details><summary>Is the methodology validated?</summary><p>This is version 1.0 of a proposed methodology, not an empirically validated framework or a guarantee of savings. It draws on <a href="https://www.lean.org/explore-lean/what-is-lean/">Lean practice</a>, <a href="https://asq.org/quality-resources/dmaic">DMAIC</a> and <a href="https://airc.nist.gov/airmf-resources/airmf/">NIST AI risk-management guidance</a>. The method was shaped by recurring discussions with AI peers and business leaders about a practical question: how can organizations distinguish the value of better work design from the additional value AI may bring, and establish whether those benefits are actually realized? Developed with AI assistance for Jair Ribeiro.</p></details>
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
    header = _detail_header(view) if view else ""
    following = _journey_next(view) if view and view != "access" else ""
    return (nav("advisory") + PRODUCT_CSS + JOURNEY_CSS
            + '<main class="wvl-product wvl-journey-product" data-analytics-section="work-value-loop-next-destinations">'
            + header + content + following + '</main>' + footer())

from __future__ import annotations

"""One editorial profile, CV download and contact experience.

The imported HTML supplies the content and structure; the portfolio owns the website styling. Its source and PDF are unchanged.
Website-only sections are inserted into the existing editorial wrapper.
Both historical public routes use this renderer, with no second landing page.
"""
from pathlib import Path
from html import escape
import site_assets
from site_media import _uri as photo_uri
from site_assets import CV_URI, EMAIL, LINKEDIN, READERS_EMAIL
from site_components import nav, footer, CV_DOWNLOAD_NAME

STATIC = Path(__file__).resolve().parents[1] / "static"
EDITORIAL_FRAGMENT = STATIC / "Jair_Ribeiro_CV_Leadership_Perspective_Fragment.html"
LEADERSHIP_PDF = "Jair_Ribeiro_CV_Leadership_Perspective.pdf"

_FORMATS = (
    ("executive", CV_DOWNLOAD_NAME, "Executive assessment", "Executive CV",
     "A concise, structured record of career progression, leadership mandates, professional achievements and qualifications.",
     "Executive search, hiring managers and direct assessment for senior leadership roles."),
    ("leadership_perspective", LEADERSHIP_PDF, "Leadership proposition",
     "Leadership Perspective CV",
     "An editorial account of my leadership philosophy, enterprise AI experience and signature work. The downloadable counterpart of this profile.",
     "Executive introductions, consulting, advisory and senior stakeholder conversations."),
    ("ats", "Jair_Ribeiro_CV_ATS.pdf", "Formal recruitment", "Recruitment-ready CV",
     "A machine-readable record of employment, qualifications, skills and languages, designed to reduce parsing issues in recruitment software.",
     "Online applications, Workday and other applicant tracking systems that accept PDFs."),
)

# Portfolio-native visual system for the imported CV content.
# The static source is intentionally not restyled: only its HTML body is used
# online. Shared root tokens and the native .btn variants own color and type.
_EDITORIAL_CONTACT_CSS = """
<style>
.site #cv-editorial{display:block;color:var(--ink);background:var(--paper);font-family:inherit;font-size:16px;line-height:1.6;letter-spacing:normal;min-width:0}
.site #cv-editorial h1,.site #cv-editorial h2,.site #cv-editorial h3,.site #cv-editorial h4,.site #cv-editorial h5,.site #cv-editorial p,.site #cv-editorial ul{margin:0}
.site #cv-editorial .reveal{opacity:1!important;transform:none!important;transition:none!important}
.site #cv-editorial .wrap{width:min(1180px,calc(100% - 44px));max-width:none;margin:0 auto;padding-left:0;padding-right:0;min-width:0}
.site #cv-editorial .eyebrow{font-family:inherit;font-size:10px;font-weight:900;letter-spacing:.16em;text-transform:uppercase;color:var(--copper);margin:0 0 14px}
.site #cv-editorial .hero,.site #cv-editorial .close{background:var(--navy);color:var(--white)}
.site #cv-editorial .hero .eyebrow,.site #cv-editorial .close .eyebrow{color:#e6aa7d}
.site #cv-editorial .hero-grid{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,.8fr);gap:clamp(28px,5vw,65px);gap:clamp(28px,5cqi,65px);align-items:stretch;padding-block:0;min-height:440px}
.site #cv-editorial .hero-grid>div{min-width:0}
.site #cv-editorial .hero-grid>div:first-child{align-self:center;padding-block:clamp(48px,6vw,80px);padding-block:clamp(48px,6cqi,80px)}
.site #cv-editorial .hero-name{font:500 clamp(52px,7vw,86px)/.97 Georgia,serif;font:500 clamp(52px,7cqi,86px)/.97 Georgia,serif;letter-spacing:-.04em;color:var(--white)}
.site #cv-editorial .hero-name span{display:block;color:#f0c09d;font:inherit;font-size:.48em;letter-spacing:-.02em;margin-top:12px}
.site #cv-editorial .hero-role{font-size:11px;line-height:1.6;font-weight:850;letter-spacing:.12em;text-transform:uppercase;color:#b8c2cf;margin:22px 0}
.site #cv-editorial .hero-thesis{font:400 clamp(18px,1.8vw,22px)/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Arial,sans-serif;font:400 clamp(18px,1.8cqi,22px)/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Arial,sans-serif;color:#c4ceda;max-width:790px}
.site #cv-editorial .hero-thesis b{font-weight:750;color:#f0c09d}
.site #cv-editorial .hero-meta{display:flex;flex-wrap:wrap;gap:8px 20px;margin-top:22px;color:#95a2b4;font-size:12px;line-height:1.6;overflow-wrap:anywhere}
.site #cv-editorial .hero-meta a{color:#c4ceda;text-underline-offset:4px}
.site #cv-editorial .portrait-frame{position:relative;width:100%;min-height:0;max-width:none;justify-self:stretch;align-self:stretch;overflow:hidden}
.site #cv-editorial .portrait-frame img{display:block;position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 15%;background:var(--navy);border-radius:0}
.site #cv-editorial .profile-quick-actions{display:flex;flex-wrap:wrap;gap:11px;margin-top:30px}
.site #cv-editorial .profile-action{gap:12px;min-height:45px;padding:0 18px;font-size:12px;font-weight:850;white-space:normal;text-align:center;border-radius:0}
.site #cv-editorial .profile-action:focus-visible,.site #cv-editorial .profile-contact-link:focus-visible{outline:2px solid var(--copper);outline-offset:4px}
.site #cv-editorial .ledger{background:#111b2c;color:var(--white);border-top:1px solid rgba(255,255,255,.09)}
.site #cv-editorial .ledger-inner{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}
.site #cv-editorial .ledger-item{padding:clamp(20px,3vw,34px) clamp(13px,2.1vw,25px);padding:clamp(20px,3cqi,34px) clamp(13px,2.1cqi,25px);border-right:1px solid rgba(255,255,255,.13)}
.site #cv-editorial .ledger-item:last-child{border-right:0}
.site #cv-editorial .ledger-cap{display:block;color:#e6aa7d;font-size:9px;font-weight:900;letter-spacing:.14em;text-transform:uppercase;margin-bottom:12px}
.site #cv-editorial .ledger-fig{font:500 clamp(24px,2.4vw,34px)/1 Georgia,serif;font:500 clamp(24px,2.4cqi,34px)/1 Georgia,serif;color:var(--white);letter-spacing:-.02em}
.site #cv-editorial .ledger-lab{font-size:13px;line-height:1.55;color:#b8c2cf;margin-top:10px}
.site #cv-editorial section.block{padding-top:clamp(48px,7vw,88px);padding-top:clamp(48px,7cqi,88px);padding-bottom:clamp(48px,7vw,88px);padding-bottom:clamp(48px,7cqi,88px)}
.site #cv-editorial .sec-head{display:flex;align-items:baseline;gap:18px;margin-bottom:clamp(26px,4vw,42px);margin-bottom:clamp(26px,4cqi,42px)}
.site #cv-editorial .sec-num{font-size:10px;font-weight:900;letter-spacing:.14em;color:var(--copper)}
.site #cv-editorial .sec-title{font:500 clamp(36px,5vw,60px)/1.03 Georgia,serif;font:500 clamp(36px,5cqi,60px)/1.03 Georgia,serif;letter-spacing:-.025em;color:var(--ink)}
.site #cv-editorial .sec-title em{font-style:normal;color:inherit}
.site #cv-editorial .thesis-wrap{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:clamp(28px,5vw,60px);gap:clamp(28px,5cqi,60px)}
.site #cv-editorial .thesis-lead{font:500 clamp(23px,2.5vw,32px)/1.3 Georgia,serif;font:500 clamp(23px,2.5cqi,32px)/1.3 Georgia,serif;color:var(--ink)}
.site #cv-editorial .thesis-body p{color:var(--muted);margin-bottom:16px;font-size:16px;line-height:1.72}
.site #cv-editorial .thesis-body p:last-child{margin-bottom:0}
.site #cv-editorial .principles{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;border:0;background:transparent}
.site #cv-editorial .principle{min-width:0;background:var(--white);border:1px solid var(--line);border-top:3px solid var(--copper);padding:clamp(18px,2.4vw,26px);padding:clamp(18px,2.4cqi,26px)}
.site #cv-editorial .principle h4{font:500 25px/1.15 Georgia,serif;margin:0 0 12px;color:var(--ink)}
.site #cv-editorial .principle p{color:var(--muted);font-size:14px;line-height:1.7}
.site #cv-editorial .xp-row{display:grid;grid-template-columns:minmax(0,210px) minmax(0,1fr);gap:clamp(20px,4vw,52px);gap:clamp(20px,4cqi,52px);padding:clamp(26px,3.8vw,44px) 0;padding:clamp(26px,3.8cqi,44px) 0;border-top:1px solid var(--line)}
.site #cv-editorial .xp-row:last-child{border-bottom:1px solid var(--line)}
.site #cv-editorial .xp-meta,.site #cv-editorial .xp-main{min-width:0}
.site #cv-editorial .xp-co{font-size:10px;font-weight:900;letter-spacing:.14em;text-transform:uppercase;color:var(--copper)}
.site #cv-editorial .xp-date{font-size:12px;color:var(--muted);margin-top:8px}
.site #cv-editorial .xp-quota{display:inline-block;margin-top:14px;padding:6px 10px;background:var(--white);border:1px solid var(--line);font-size:11px;font-weight:750;color:var(--ink)}
.site #cv-editorial .xp-main h3{font:500 clamp(23px,2.7vw,32px)/1.14 Georgia,serif;font:500 clamp(23px,2.7cqi,32px)/1.14 Georgia,serif;margin-bottom:8px;color:var(--ink)}
.site #cv-editorial .xp-scope{font-size:15px;line-height:1.7;color:var(--muted);margin-bottom:18px}
.site #cv-editorial .xp-wins{display:flex;flex-direction:column;gap:12px;padding:0;list-style:none}
.site #cv-editorial .xp-wins li{display:grid;grid-template-columns:minmax(88px,auto) minmax(0,1fr);align-items:start;gap:16px;font-size:15px;color:var(--ink)}
.site #cv-editorial .xp-val{color:var(--copper);font:500 17px/1.5 Georgia,serif;overflow-wrap:anywhere}
.site #cv-editorial .xp-val.neutral{color:var(--muted)}
.site #cv-editorial .xp-wins p{line-height:1.65;color:var(--muted)}
.site #cv-editorial .xp-wins p b{color:var(--ink)}
.site #cv-editorial .smor{background:var(--soft);border-block:1px solid var(--line)}
.site #cv-editorial .smor-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.site #cv-editorial .card{min-width:0;display:flex;flex-direction:column;background:var(--white);border:1px solid var(--line);border-radius:0;padding:clamp(18px,2.4vw,26px);padding:clamp(18px,2.4cqi,26px)}
.site #cv-editorial .card-tag{font-size:9px;font-weight:900;letter-spacing:.14em;text-transform:uppercase;color:var(--copper);margin-bottom:7px}
.site #cv-editorial .card-client{font-size:12px;line-height:1.55;color:var(--muted);margin-bottom:17px}
.site #cv-editorial .card-client b{color:var(--ink);font-weight:750}
.site #cv-editorial .card h4{font:500 clamp(22px,2.3vw,25px)/1.15 Georgia,serif;font:500 clamp(22px,2.3cqi,25px)/1.15 Georgia,serif;color:var(--ink);margin-bottom:12px}
.site #cv-editorial .card p{flex:1;font-size:14px;line-height:1.68;color:var(--muted);margin-bottom:16px}
.site #cv-editorial .card p b{color:var(--ink)}
.site #cv-editorial .card-edge{color:var(--copper);border-top:1px solid var(--line);padding-top:14px;font-size:12px;font-weight:800;line-height:1.5}
.site #cv-editorial .card.flagship{grid-column:span 2;background:var(--navy);color:var(--white);border-color:var(--navy)}
.site #cv-editorial .card.flagship .card-tag,.site #cv-editorial .card.flagship .card-edge{color:#e6aa7d}
.site #cv-editorial .card.flagship .card-client,.site #cv-editorial .card.flagship p{color:#b8c2cf}
.site #cv-editorial .card.flagship .card-client b,.site #cv-editorial .card.flagship h4{color:var(--white)}
.site #cv-editorial .card.flagship p b{color:#f0c09d}
.site #cv-editorial .card.flagship h4{font-size:clamp(25px,3vw,34px);font-size:clamp(25px,3cqi,34px)}
.site #cv-editorial .card.flagship .card-edge{border-color:rgba(255,255,255,.13)}
.site #cv-editorial .smor-foot{margin:30px auto 0;max-width:780px;font:500 clamp(19px,2vw,24px)/1.45 Georgia,serif;font:500 clamp(19px,2cqi,24px)/1.45 Georgia,serif;text-align:center;color:var(--ink)}
.site #cv-editorial .smor-foot b{color:var(--copper)}
.site #cv-editorial .foot-grid{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:clamp(28px,5vw,65px);gap:clamp(28px,5cqi,65px)}
.site #cv-editorial .cred-block{margin-bottom:32px}
.site #cv-editorial .cred-block:last-child{margin-bottom:0}
.site #cv-editorial .cred-block h5{font-size:10px;font-weight:900;letter-spacing:.14em;text-transform:uppercase;color:var(--copper);padding-bottom:10px;border-bottom:1px solid var(--line);margin-bottom:17px}
.site #cv-editorial .cred-list{padding:0;list-style:none;display:flex;flex-direction:column;gap:12px}
.site #cv-editorial .cred-list li{display:grid;grid-template-columns:minmax(0,110px) minmax(0,1fr);gap:14px;font-size:14px;line-height:1.65;color:var(--muted)}
.site #cv-editorial .cred-list b{color:var(--ink)}
.site #cv-editorial .cred-list .yr{font-size:12px;color:var(--copper);font-weight:850}
.site #cv-editorial .lang-row{display:flex;flex-direction:column;gap:13px}
.site #cv-editorial .lang{display:flex;align-items:center;gap:12px;font-size:14px;color:var(--ink)}
.site #cv-editorial .lang .ln{width:90px;font-weight:750}
.site #cv-editorial .lang .bar{flex:1;height:3px;background:var(--line);position:relative}
.site #cv-editorial .lang .bar span{position:absolute;left:0;top:0;height:100%;background:var(--copper)}
.site #cv-editorial .lang .pc{width:48px;color:var(--muted);font-size:12px;text-align:right}
.site #cv-editorial .tags{display:flex;flex-wrap:wrap;gap:8px}
.site #cv-editorial .tag{font-size:11px;font-weight:700;color:var(--ink);background:var(--white);border:1px solid var(--line);padding:9px 11px}
.site #cv-editorial .persona{font-size:15px;line-height:1.72;color:var(--muted)}
.site #cv-editorial .persona b{color:var(--ink)}
.site #cv-editorial #cv-downloads{scroll-margin-top:80px;background:var(--soft);border-bottom:1px solid var(--line);padding:clamp(38px,5vw,64px) 0;padding:clamp(38px,5cqi,64px) 0}
.site #cv-editorial .profile-download-heading{display:flex;align-items:flex-end;justify-content:space-between;gap:20px;flex-wrap:wrap;margin-bottom:26px}
.site #cv-editorial .profile-download-heading p{color:var(--muted);font-size:15px;max-width:790px;margin-top:14px;line-height:1.72}
.site #cv-editorial .profile-download-grid,.site #cv-editorial .profile-route-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.site #cv-editorial .profile-format{display:flex;flex-direction:column;min-width:0;background:var(--white);border:1px solid var(--line);padding:clamp(18px,2.4vw,26px);padding:clamp(18px,2.4cqi,26px)}
.site #cv-editorial .profile-format-featured{background:var(--navy);border-color:var(--navy);border-top:3px solid var(--copper);color:var(--white)}
.site #cv-editorial .profile-format .eyebrow,.site #cv-editorial .profile-route .eyebrow{font-size:9px;letter-spacing:.14em;margin-bottom:12px}
.site #cv-editorial .profile-format-featured .eyebrow{color:#e6aa7d}
.site #cv-editorial .profile-format h3,.site #cv-editorial .profile-route h3{font:500 clamp(22px,2.3vw,25px)/1.15 Georgia,serif;font:500 clamp(22px,2.3cqi,25px)/1.15 Georgia,serif;color:var(--ink);margin-bottom:12px}
.site #cv-editorial .profile-format-featured h3{color:var(--white)}
.site #cv-editorial .profile-format p{font-size:14px;line-height:1.68;color:var(--muted);margin-bottom:16px}
.site #cv-editorial .profile-format-featured p{color:#b8c2cf}
.site #cv-editorial .profile-format .profile-purpose{margin-top:auto;padding-top:14px;border-top:1px solid var(--line)}
.site #cv-editorial .profile-format-featured .profile-purpose{border-color:rgba(255,255,255,.17)}
.site #cv-editorial .profile-purpose strong{display:block;font-size:9px;font-weight:900;text-transform:uppercase;letter-spacing:.14em;color:var(--copper);margin-bottom:6px}
.site #cv-editorial .profile-format-featured .profile-purpose strong{color:#e6aa7d}
.site #cv-editorial .profile-format .profile-action{width:100%;margin-top:4px;justify-content:space-between}
.site #cv-editorial .profile-file-note{margin-top:17px;font-size:12px;line-height:1.6;color:var(--muted)}
.site #cv-editorial .profile-fit{padding:clamp(48px,6vw,76px) 0;padding:clamp(48px,6cqi,76px) 0;border-top:1px solid var(--line);background:var(--white)}
.site #cv-editorial .profile-fit-grid{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,.65fr);gap:clamp(24px,4vw,55px);gap:clamp(24px,4cqi,55px);align-items:center}
.site #cv-editorial .profile-fit .sec-title{margin-bottom:18px}
.site #cv-editorial .profile-fit p{font-size:15px;color:var(--muted);line-height:1.72;margin-bottom:16px}
.site #cv-editorial .profile-fit .tags{margin-bottom:17px}
.site #cv-editorial .profile-fit-photo{margin:0;border:1px solid var(--line)}
.site #cv-editorial .profile-fit-photo img{display:block;width:100%;height:auto;max-height:300px;object-fit:cover}
.site #cv-editorial #contact-pathways{scroll-margin-top:80px}
.site #cv-editorial .close{padding:clamp(48px,6vw,78px) 0;padding:clamp(48px,6cqi,78px) 0;text-align:center}
.site #cv-editorial .close h2{font:500 clamp(32px,4.4vw,54px)/1.08 Georgia,serif;font:500 clamp(32px,4.4cqi,54px)/1.08 Georgia,serif;letter-spacing:-.025em;max-width:29ch;margin:18px auto 22px;color:var(--white)}
.site #cv-editorial .close h2 b{color:#f0c09d;font-weight:500}
.site #cv-editorial .profile-close-intro{max-width:790px;margin:0 auto 28px;color:#b8c2cf;font-size:15px;line-height:1.72}
.site #cv-editorial .profile-route-grid{text-align:left;margin:28px 0}
.site #cv-editorial .profile-route{display:flex;flex-direction:column;min-width:0;background:#132035;border:1px solid rgba(255,255,255,.12);padding:clamp(18px,2.4vw,26px);padding:clamp(18px,2.4cqi,26px)}
.site #cv-editorial .profile-route .eyebrow{color:#e6aa7d}
.site #cv-editorial .profile-route h3{color:var(--white)}
.site #cv-editorial .profile-route p{font-size:14px;color:#b8c2cf;line-height:1.68;margin-bottom:18px}
.site #cv-editorial .profile-contact-link{display:block;overflow-wrap:anywhere;margin-top:auto;padding-top:15px;border-top:1px solid rgba(255,255,255,.12);color:#e6aa7d!important;text-decoration:none;font-size:12px;font-weight:850;line-height:1.55}
.site #cv-editorial .profile-contact-link:hover{text-decoration:underline}
.site #cv-editorial .profile-contact-extra,.site #cv-editorial .profile-explore{display:flex;flex-wrap:wrap;justify-content:center;gap:12px 25px;margin-top:20px}
.site #cv-editorial .profile-contact-extra a,.site #cv-editorial .profile-explore a{font-size:12px;font-weight:800;color:#e6aa7d!important;text-decoration:underline;text-underline-offset:4px}
.site #cv-editorial .profile-contact-extra span{font-size:12px;color:#b8c2cf}
.site #cv-editorial .profile-explore{border-top:1px solid rgba(255,255,255,.13);padding-top:20px;margin-top:32px}
/* Respond to the actual content canvas, including a zoomed masked iframe.
   Unlike device-width rules, this also reacts to Split View and window resizing. */
.site #cv-editorial{container-type:inline-size;container-name:cv-profile}
.site #cv-editorial .smor>.block{padding-block:clamp(48px,7cqi,88px)}
@container cv-profile (max-width:950px){
  .site #cv-editorial .wrap{width:calc(100% - 40px)}
  .site #cv-editorial .hero-grid{grid-template-columns:minmax(0,1.55fr) minmax(0,1fr);gap:24px;padding-block:0;min-height:350px}
  .site #cv-editorial .hero-grid>div:first-child{padding-block:38px}
  .site #cv-editorial .hero-name{font-size:clamp(44px,6.8cqi,66px)}
  .site #cv-editorial .hero-thesis{font-size:17px}
  .site #cv-editorial .hero-role{margin:17px 0}
  .site #cv-editorial .hero-meta{gap:7px 14px;margin-top:17px}
  .site #cv-editorial .profile-quick-actions{margin-top:22px}
  .site #cv-editorial .portrait-frame{justify-self:stretch;max-width:none}
  .site #cv-editorial .ledger-inner{grid-template-columns:repeat(2,minmax(0,1fr))}
  .site #cv-editorial .ledger-item{padding:21px 18px}
  .site #cv-editorial .ledger-item:nth-child(2){border-right:0}
  .site #cv-editorial .ledger-item:nth-child(-n+2){border-bottom:1px solid rgba(255,255,255,.13)}
  .site #cv-editorial .ledger-fig{font-size:43px}
  .site #cv-editorial .sec-title{font-size:clamp(34px,5.2cqi,46px)}
  .site #cv-editorial section.block{padding-top:48px;padding-bottom:48px}
  .site #cv-editorial .smor>.block{padding-block:48px}
  .site #cv-editorial .sec-head{margin-bottom:26px}
  .site #cv-editorial .thesis-wrap,.site #cv-editorial .foot-grid{gap:28px}
  .site #cv-editorial .principles,.site #cv-editorial .profile-download-grid,.site #cv-editorial .profile-route-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
  .site #cv-editorial .principles>.principle:last-child,.site #cv-editorial .profile-download-grid>.profile-format:first-child,.site #cv-editorial .profile-route-grid>.profile-route:last-child{grid-column:1/-1}
  .site #cv-editorial .xp-row{grid-template-columns:minmax(0,155px) minmax(0,1fr);gap:24px;padding:26px 0}
  .site #cv-editorial .xp-main h3{font-size:25px}
  .site #cv-editorial .xp-wins li{grid-template-columns:minmax(70px,auto) minmax(0,1fr);gap:12px}
  .site #cv-editorial .smor-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
  .site #cv-editorial .profile-fit-grid{grid-template-columns:minmax(0,1.4fr) minmax(0,.8fr);gap:24px}
}
@container cv-profile (max-width:599px){
  .site #cv-editorial .wrap{width:calc(100% - 32px)}
  .site #cv-editorial .hero-grid{grid-template-columns:minmax(0,1fr) minmax(88px,30%);column-gap:13px;row-gap:12px;padding-top:26px;padding-bottom:27px;align-items:start;min-height:0}
  /* Place the small portrait beside the name, not in a second tall hero. */
  .site #cv-editorial .hero-grid>div:first-child{display:contents;padding:0}
  .site #cv-editorial .hero-grid .eyebrow{grid-column:1/-1;grid-row:1;margin:0;font-size:9px;letter-spacing:.11em}
  .site #cv-editorial .hero-grid .hero-name{grid-column:1;grid-row:2;font-size:clamp(32px,10cqi,48px);line-height:1.04;align-self:center;overflow-wrap:normal}
  .site #cv-editorial .hero-name span{font-size:.53em;line-height:1.14;margin-top:8px}
  .site #cv-editorial .portrait-frame{grid-column:2;grid-row:2;justify-self:end;align-self:center;max-width:140px;width:100%;margin:0}
  .site #cv-editorial .portrait-frame img{position:static;width:100%;height:auto;aspect-ratio:1/1;object-fit:cover;object-position:center top}
  .site #cv-editorial .hero-role{grid-column:1/-1;grid-row:3;margin:0;font-size:9px;letter-spacing:.09em;line-height:1.5}
  .site #cv-editorial .hero-thesis{grid-column:1/-1;grid-row:4;font-size:16px;line-height:1.55;max-width:none}
  .site #cv-editorial .hero-meta{grid-column:1/-1;grid-row:5;margin:0;gap:6px 12px;font-size:11px;line-height:1.5}
  .site #cv-editorial .profile-quick-actions{grid-column:1/-1;grid-row:6;margin:4px 0 0;gap:9px}
  .site #cv-editorial .profile-quick-actions .profile-action{flex:1 1 124px;padding:9px 10px;min-height:44px}
  .site #cv-editorial .ledger-inner{grid-template-columns:repeat(2,minmax(0,1fr))}
  .site #cv-editorial .ledger-item{padding:14px 11px;min-width:0}
  .site #cv-editorial .ledger-cap{font-size:8px;letter-spacing:.08em;margin-bottom:8px;line-height:1.4}
  .site #cv-editorial .ledger-fig{font-size:clamp(29px,9cqi,40px)}
  .site #cv-editorial .ledger-lab{font-size:11px;line-height:1.45;margin-top:7px;overflow-wrap:anywhere}
  .site #cv-editorial .ledger-item:nth-child(2){border-right:0}
  .site #cv-editorial .ledger-item:nth-child(-n+2){border-bottom:1px solid rgba(255,255,255,.13)}
  .site #cv-editorial .sec-title{font-size:clamp(28px,8cqi,36px);line-height:1.12}
  .site #cv-editorial .sec-head{gap:12px;margin-bottom:20px}
  .site #cv-editorial .thesis-lead{font-size:23px}
  .site #cv-editorial .thesis-wrap,.site #cv-editorial .foot-grid,.site #cv-editorial .profile-fit-grid{grid-template-columns:1fr;gap:22px}
  .site #cv-editorial section.block,.site #cv-editorial .smor>.block{padding-top:34px;padding-bottom:34px}
  .site #cv-editorial #cv-downloads,.site #cv-editorial .profile-fit,.site #cv-editorial .close{padding:32px 0}
  .site #cv-editorial .profile-download-heading{margin-bottom:18px}
  .site #cv-editorial .profile-download-heading p{margin-top:10px}
  .site #cv-editorial .principles,.site #cv-editorial .profile-download-grid,.site #cv-editorial .profile-route-grid,.site #cv-editorial .smor-grid{grid-template-columns:1fr;gap:12px}
  .site #cv-editorial .card.flagship,.site #cv-editorial .profile-download-grid>.profile-format:first-child,.site #cv-editorial .profile-route-grid>.profile-route:last-child,.site #cv-editorial .principles>.principle:last-child{grid-column:1/-1}
  .site #cv-editorial .profile-format,.site #cv-editorial .profile-route,.site #cv-editorial .card,.site #cv-editorial .principle{padding:18px}
  .site #cv-editorial .xp-row{grid-template-columns:1fr;gap:12px;padding:23px 0}
  .site #cv-editorial .xp-main h3{font-size:24px}
  .site #cv-editorial .xp-wins li{grid-template-columns:1fr;gap:3px}
  .site #cv-editorial .xp-quota{margin-top:8px}
  .site #cv-editorial .cred-list li{grid-template-columns:1fr;gap:3px}
  .site #cv-editorial .profile-fit-photo{max-width:100%}
  .site #cv-editorial .profile-fit-photo img{max-height:210px}
  .site #cv-editorial .profile-fit .tag{white-space:normal}
  .site #cv-editorial .profile-contact-extra,.site #cv-editorial .profile-explore{gap:10px 16px}
  .site #cv-editorial .close h2{font-size:32px}
}
/* Older browsers without container queries retain a conservative width fallback.
   Explicit device queries cover the legacy masked frame without changing its adapter. */
@supports not (container-type:inline-size){
@media(max-width:950px),(max-device-width:950px){
  .site #cv-editorial .wrap{width:calc(100% - 40px)}
  .site #cv-editorial .hero-grid{grid-template-columns:minmax(0,1.55fr) minmax(0,1fr);gap:24px;padding-block:0;min-height:350px}
  .site #cv-editorial .hero-grid>div:first-child{padding-block:38px}
  .site #cv-editorial .hero-name{font-size:clamp(44px,6.8vw,66px)}
  .site #cv-editorial .hero-thesis{font-size:17px}
  .site #cv-editorial .hero-role{margin:17px 0}
  .site #cv-editorial .hero-meta{gap:7px 14px;margin-top:17px}
  .site #cv-editorial .profile-quick-actions{margin-top:22px}
  .site #cv-editorial .portrait-frame{justify-self:stretch;max-width:none}
  .site #cv-editorial .ledger-inner{grid-template-columns:repeat(2,minmax(0,1fr))}
  .site #cv-editorial .ledger-item{padding:21px 18px}
  .site #cv-editorial .ledger-item:nth-child(2){border-right:0}
  .site #cv-editorial .ledger-item:nth-child(-n+2){border-bottom:1px solid rgba(255,255,255,.13)}
  .site #cv-editorial .ledger-fig{font-size:43px}
  .site #cv-editorial .sec-title{font-size:clamp(34px,5.2vw,46px)}
  .site #cv-editorial section.block{padding-top:48px;padding-bottom:48px}
  .site #cv-editorial .smor>.block{padding-block:48px}
  .site #cv-editorial .sec-head{margin-bottom:26px}
  .site #cv-editorial .thesis-wrap,.site #cv-editorial .foot-grid{gap:28px}
  .site #cv-editorial .principles,.site #cv-editorial .profile-download-grid,.site #cv-editorial .profile-route-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
  .site #cv-editorial .principles>.principle:last-child,.site #cv-editorial .profile-download-grid>.profile-format:first-child,.site #cv-editorial .profile-route-grid>.profile-route:last-child{grid-column:1/-1}
  .site #cv-editorial .xp-row{grid-template-columns:minmax(0,155px) minmax(0,1fr);gap:24px;padding:26px 0}
  .site #cv-editorial .xp-main h3{font-size:25px}
  .site #cv-editorial .xp-wins li{grid-template-columns:minmax(70px,auto) minmax(0,1fr);gap:12px}
  .site #cv-editorial .smor-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
  .site #cv-editorial .profile-fit-grid{grid-template-columns:minmax(0,1.4fr) minmax(0,.8fr);gap:24px}
}
@media(max-width:599px),(max-device-width:599px){
  .site #cv-editorial .wrap{width:calc(100% - 32px)}
  .site #cv-editorial .hero-grid{grid-template-columns:minmax(0,1fr) minmax(88px,30%);column-gap:13px;row-gap:12px;padding-top:26px;padding-bottom:27px;align-items:start;min-height:0}
  /* Place the small portrait beside the name, not in a second tall hero. */
  .site #cv-editorial .hero-grid>div:first-child{display:contents;padding:0}
  .site #cv-editorial .hero-grid .eyebrow{grid-column:1/-1;grid-row:1;margin:0;font-size:9px;letter-spacing:.11em}
  .site #cv-editorial .hero-grid .hero-name{grid-column:1;grid-row:2;font-size:clamp(32px,10vw,48px);line-height:1.04;align-self:center;overflow-wrap:normal}
  .site #cv-editorial .hero-name span{font-size:.53em;line-height:1.14;margin-top:8px}
  .site #cv-editorial .portrait-frame{grid-column:2;grid-row:2;justify-self:end;align-self:center;max-width:140px;width:100%;margin:0}
  .site #cv-editorial .portrait-frame img{position:static;width:100%;height:auto;aspect-ratio:1/1;object-fit:cover;object-position:center top}
  .site #cv-editorial .hero-role{grid-column:1/-1;grid-row:3;margin:0;font-size:9px;letter-spacing:.09em;line-height:1.5}
  .site #cv-editorial .hero-thesis{grid-column:1/-1;grid-row:4;font-size:16px;line-height:1.55;max-width:none}
  .site #cv-editorial .hero-meta{grid-column:1/-1;grid-row:5;margin:0;gap:6px 12px;font-size:11px;line-height:1.5}
  .site #cv-editorial .profile-quick-actions{grid-column:1/-1;grid-row:6;margin:4px 0 0;gap:9px}
  .site #cv-editorial .profile-quick-actions .profile-action{flex:1 1 124px;padding:9px 10px;min-height:44px}
  .site #cv-editorial .ledger-inner{grid-template-columns:repeat(2,minmax(0,1fr))}
  .site #cv-editorial .ledger-item{padding:14px 11px;min-width:0}
  .site #cv-editorial .ledger-cap{font-size:8px;letter-spacing:.08em;margin-bottom:8px;line-height:1.4}
  .site #cv-editorial .ledger-fig{font-size:clamp(29px,9vw,40px)}
  .site #cv-editorial .ledger-lab{font-size:11px;line-height:1.45;margin-top:7px;overflow-wrap:anywhere}
  .site #cv-editorial .ledger-item:nth-child(2){border-right:0}
  .site #cv-editorial .ledger-item:nth-child(-n+2){border-bottom:1px solid rgba(255,255,255,.13)}
  .site #cv-editorial .sec-title{font-size:clamp(28px,8vw,36px);line-height:1.12}
  .site #cv-editorial .sec-head{gap:12px;margin-bottom:20px}
  .site #cv-editorial .thesis-lead{font-size:23px}
  .site #cv-editorial .thesis-wrap,.site #cv-editorial .foot-grid,.site #cv-editorial .profile-fit-grid{grid-template-columns:1fr;gap:22px}
  .site #cv-editorial section.block,.site #cv-editorial .smor>.block{padding-top:34px;padding-bottom:34px}
  .site #cv-editorial #cv-downloads,.site #cv-editorial .profile-fit,.site #cv-editorial .close{padding:32px 0}
  .site #cv-editorial .profile-download-heading{margin-bottom:18px}
  .site #cv-editorial .profile-download-heading p{margin-top:10px}
  .site #cv-editorial .principles,.site #cv-editorial .profile-download-grid,.site #cv-editorial .profile-route-grid,.site #cv-editorial .smor-grid{grid-template-columns:1fr;gap:12px}
  .site #cv-editorial .card.flagship,.site #cv-editorial .profile-download-grid>.profile-format:first-child,.site #cv-editorial .profile-route-grid>.profile-route:last-child,.site #cv-editorial .principles>.principle:last-child{grid-column:1/-1}
  .site #cv-editorial .profile-format,.site #cv-editorial .profile-route,.site #cv-editorial .card,.site #cv-editorial .principle{padding:18px}
  .site #cv-editorial .xp-row{grid-template-columns:1fr;gap:12px;padding:23px 0}
  .site #cv-editorial .xp-main h3{font-size:24px}
  .site #cv-editorial .xp-wins li{grid-template-columns:1fr;gap:3px}
  .site #cv-editorial .xp-quota{margin-top:8px}
  .site #cv-editorial .cred-list li{grid-template-columns:1fr;gap:3px}
  .site #cv-editorial .profile-fit-photo{max-width:100%}
  .site #cv-editorial .profile-fit-photo img{max-height:210px}
  .site #cv-editorial .profile-fit .tag{white-space:normal}
  .site #cv-editorial .profile-contact-extra,.site #cv-editorial .profile-explore{gap:10px 16px}
  .site #cv-editorial .close h2{font-size:32px}
}
}
</style>
"""


def _download_section() -> str:
    cards = []
    for key, filename, audience, title, description, purpose in _FORMATS:
        featured = key == "executive"
        href = CV_URI if filename == CV_DOWNLOAD_NAME else f"app/static/{filename}"
        event = f"cv_download_{key}_contact"
        action = "btn primary profile-action" if featured else "btn dark profile-action"
        download = (
            f'<a class="{action}" href="{escape(href, quote=True)}" '
            f'download="{escape(filename, quote=True)}" data-hq-event="{event}" '
            f'aria-label="Download {escape(title, quote=True)} (PDF)">'
            'Download PDF <span aria-hidden="true">↓</span></a>'
            if href and (STATIC / filename).is_file()
            else '<p role="status">PDF temporarily unavailable.</p>'
        )
        cards.append(
            f'<article class="profile-format{" profile-format-featured" if featured else ""}">'
            f'<div class="eyebrow">{escape(audience)} · PDF</div>'
            f'<h3>{escape(title)}</h3><p>{escape(description)}</p>'
            f'<p class="profile-purpose"><strong>Best suited to</strong>{escape(purpose)}</p>'
            f'{download}</article>'
        )
    return (
        '<section id="cv-downloads" aria-labelledby="cv-download-title" data-analytics-section="cv-formats">'
        '<div id="contact-cv" class="wrap"><div class="profile-download-heading"><div>'
        '<div class="eyebrow">Professional profile · Three formats</div>'
        '<h2 id="cv-download-title" class="sec-title">Download my <em>CV.</em></h2>'
        '<p>One professional record, three ways to assess it. Choose the version that suits the decision at hand.</p>'
        '</div></div><div class="profile-download-grid">' + "".join(cards) + '</div>'
        '<p class="profile-file-note">All formats are direct PDF downloads. '
        'For automated applications, review the imported fields before submitting.</p></div></section>'
    )


def _career_fit() -> str:
    photo = getattr(site_assets, "CONTACT_URI", "") or getattr(site_assets, "ABOUT_BW_URI", "")
    picture = (
        f'<figure class="profile-fit-photo"><img src="{escape(photo, quote=True)}" '
        'alt="Jair Ribeiro contributing to an industry leadership panel" loading="lazy" decoding="async"></figure>'
        if photo else ""
    )
    return (
        '<section class="profile-fit" id="career-fit" aria-labelledby="career-fit-title" '
        'data-analytics-section="contact-career-fit"><div class="wrap profile-fit-grid"><div>'
        '<div class="eyebrow">Where my experience fits</div>'
        '<h2 id="career-fit-title" class="sec-title">Start with the <em>business problem.</em></h2>'
        '<p>A team can have access to AI and still spend hours checking results or correcting the same mistakes. '
        'I work with business and engineering leaders to find the cause, change the process and agree how to measure the difference.</p>'
        '<div class="tags">'
        '<span class="tag">Enterprise AI &amp; Data leadership</span>'
        '<span class="tag">AI adoption, coaching &amp; workflow change</span>'
        '<span class="tag">AI agent development &amp; multi-agent orchestration</span>'
         '<span class="tag">Abacus.ai · Lovable · Azure OpenAI</span>'
        '<span class="tag">Operating models &amp; Centers of Excellence</span>'
        '<span class="tag">AI governance &amp; Responsible AI</span>'
        '<span class="tag">Portfolio prioritization, value &amp; cross-functional delivery</span>'
        '<span class="tag">Client engagement &amp; delivery leadership</span><span class="tag">Selected advisory &amp; interim leadership</span>'
        '</div><p>Based in Gothenburg · Leadership opportunities across Sweden, including Stockholm · '
        'Hybrid, remote and travel arrangements considered.</p></div>' + picture + '</div></section>'
    )


def _contact_close() -> str:
    email = escape(EMAIL, quote=True)
    linkedin = escape(LINKEDIN, quote=True)
    readers = escape(READERS_EMAIL, quote=True)
    return (
        '<section class="close" id="contact-pathways" aria-labelledby="contact-title" '
        'data-analytics-section="contact-pathways"><div class="wrap">'
        '<div class="eyebrow">Get in touch</div>'
        '<h2 id="contact-title">What would you like your team to <b>do differently?</b></h2>'
        '<p class="profile-close-intro">Tell me a little about the work and where you see room for improvement. A few lines are enough to start a conversation.</p>'
        '<div class="profile-route-grid">'
        '<article class="profile-route"><div class="eyebrow">Leadership &amp; collaboration</div>'
        '<h3>Direct contact</h3><p>I’m open to permanent and interim AI and data leadership roles across Sweden. I’d be glad to hear about your team or a speaking invitation.</p>'
        f'<a class="profile-contact-link" href="mailto:{email}" data-hq-event="contact_personal_route">{email} →</a></article>'
        '<article class="profile-route"><div class="eyebrow">Selective pro-bono advisory</div>'
        '<h3>Focused decision review</h3><p>Submit a specific AI or data leadership decision for individual review. '
        'Focused discussions are free, subject to relevance and availability.</p>'
        '<a class="profile-contact-link" href="?page=advisory" target="_self" data-hq-event="contact_advisory_route">Explore Executive Advisory →</a></article>'
        '<article class="profile-route"><div class="eyebrow">Free Executive AI Reader Library</div>'
        '<h3>Reader assistance</h3><p>Help with free registration, complete publications and available infographic PDFs.</p>'
        f'<a class="profile-contact-link" href="mailto:{readers}" data-hq-event="contact_reader_route">{readers} →</a></article>'
        '</div><div class="profile-contact-extra">'
        f'<a href="{linkedin}" target="_blank" rel="noopener" data-hq-event="linkedin_contact">Connect on LinkedIn ↗</a>'
        '<a href="tel:+46767612158" data-hq-event="contact_phone">+46 76 761 21 58</a>'
        '<span>Gothenburg, Sweden</span></div>'
        '</div></section>'
    )


def cv_downloads() -> str:
    """Render the canonical Contact & CV page for both public entry URLs."""
    # Do not load the source's external font links or embedded stylesheet.
    # Preserve the original body, including text, images and semantic markup.
    source = EDITORIAL_FRAGMENT.read_text(encoding="utf-8")
    marker = '<div id="cv-editorial"'
    if source.count(marker) != 1:
        raise ValueError("Editorial body marker missing or ambiguous.")
    editorial = source[source.index(marker):]
    # Website introduction only. Keep the approved standalone CVs intact.
    editorial = editorial.replace("from AI ambition to owned value.", "Enterprise AI &amp; Data Leader", 1)
    editorial = editorial.replace(
        "I bring the <b>buyer's side of AI</b> to the table — the view of the enterprise that has to invest in it, adopt it, run it and prove its value.",
        "I lead <b>AI and data teams</b> and work with the people who use what we build. I’m open to permanent and interim leadership roles across Sweden.",
        1,
    )
    # Website hero uses the owner's approved portrait, separate from the CV PDFs.
    portrait = photo_uri("about-personal-portrait.webp") or "app/static/contact-portrait-1440.webp"
    portrait_start = editorial.index('<div class="portrait-frame">')
    portrait_end = editorial.index('</div>', portrait_start)
    editorial = (
        editorial[:portrait_start]
        + f'<div class="portrait-frame"><img src="{escape(portrait, quote=True)}" '
          'alt="Jair Ribeiro" width="1376" height="1899" '
          'loading="eager" fetchpriority="high" decoding="async">'
        + editorial[portrait_end:]
    )
    # Keep the opening impact ledger employer-neutral; preserve the detailed
    # employer attribution in the career history and the downloadable CVs.
    ledger_start = editorial.index('<section class="ledger"')
    ledger_end = editorial.index('</section>', ledger_start)
    ledger = editorial[ledger_start:ledger_end]
    for previous, revised in (
        ('Portfolio discipline', 'Shared priorities'),
        ('Initiatives shaped', 'AI projects and prototypes'),
        ('Trusted data at scale', 'Analytics operations'),
        ('Adoption, not just tech', 'Practical AI skills'),
        ("AI opportunities consolidated into one enterprise portfolio, ranked on value, feasibility, readiness and risk",
         "AI proposals we could compare using the same questions about value, risk and readiness"),
        ("AI initiatives, PoCs and projects shaped across two Volvo AI roles",
         "Initiatives and prototypes I helped shape with colleagues across two Volvo roles"),
        ("Users served by the Power BI Premium capacity owned end to end at Volvo Trucks",
         "People who relied on the Power BI Premium capacity I managed with platform specialists"),
        ("Hands-on AI learning sessions delivered to international teams at Volvo Group",
         "Sessions I led where colleagues tested AI on familiar tasks and checked the results"),
    ):
        ledger = ledger.replace(previous, revised)
    editorial = editorial[:ledger_start] + ledger + editorial[ledger_end:]
    # Keep narrative, employer-specific evidence and signature work consistent
    # with the approved opening metrics without altering the downloadable files.
    for previous, revised in (
        ("make the business problem, expected value and feasibility explicit before choosing technology; build one portfolio instead of a hundred pilots;",
         "make the business problem explicit before choosing technology; consolidate AI opportunities into enterprise portfolios and rank them on value, feasibility, readiness, reusability and risk;"),
        ("Every opportunity is judged on business priority, readiness and data conditions — not on technology appeal alone.",
         "Every opportunity is assessed on business value, feasibility, readiness, reusability and risk — with data conditions and business priorities informing the decision."),
        ("I lead across functions without relying on hierarchy — business, IT, legal, compliance and engineering in the same room, moving in the same direction.",
         "I lead through business managers, engineering leaders and multidisciplinary teams, bringing business, IT, legal and compliance together around shared priorities, delivery expectations and accountability."),
        ("Consolidated 80+ AI opportunities into <b>one enterprise portfolio</b>; led assessment, design and development of dozens of leadership-sponsored cases.",
         "Directed an <b>80+ opportunity enterprise AI portfolio</b>, leading business and technical assessment, requirements and development priorities, and ranking opportunities on value, feasibility, readiness, reusability and risk."),
        ("Held both technical and business ownership of the Power BI Premium capacity serving more than 4,000 users.",
         "Owned the Premium analytics capacity (Power BI Premium) end to end, covering technical and business responsibilities and serving more than 4,000 users."),
        ("Delivered <b>100+ practical AI learning sessions</b>, driving adoption and a shared vocabulary across international teams.",
         "Delivered <b>100+ hands-on AI learning sessions, workshops and hackathons</b> to international teams, building shared understanding and supporting adoption."),
        ("every opportunity scored on <b>value, feasibility, readiness and risk</b>",
         "every opportunity ranked on <b>value, feasibility, readiness, reusability and risk</b>"),
        ("100+ sessions that built demand",
         "100+ hands-on AI learning activities"),
        ("Delivered over a hundred practical AI learning sessions, creating the <b>shared understanding that turns AI from an IT topic into a business one</b>.",
         "Delivered 100+ hands-on AI learning sessions, workshops and hackathons to international teams, building <b>shared understanding of how AI can support everyday business work</b>."),
        ("Owned both the technical and business sides of the Power BI Premium capacity — the <b>trusted data foundation</b> that any credible AI ambition stands on.",
         "Owned the Premium analytics capacity (Power BI Premium) end to end, supporting 4,000+ users and providing a <b>trusted data foundation</b> for business analytics and AI."),
        ("AI portfolio &amp; value realization</span><span class=\"tag\">Adoption &amp; workflow change",
         "AI portfolio &amp; value realization</span><span class=\"tag\">AI literacy, adoption &amp; workflow change"),
    ):
        editorial = editorial.replace(previous, revised, 1)
    editorial = editorial.replace(
        "Led requirements, development and testing of GenAI prototypes, including a <b>multilingual Customer Interview Analyzer</b> for product-owner review.",
        "Led and managed GenAI prototype requirements, development and testing with technical teams, including a <b>multilingual Customer Interview Analyzer</b> for product-owner review.",
        1,
    )
    # Complementary hands-on agent skills — distinct from enterprise deployments.
    editorial = editorial.replace(
        '<span class="tag">Generative &amp; agentic AI</span>',
        '<span class="tag">Generative &amp; agentic AI</span><span class="tag">AI agent development &amp; orchestration</span>',
        1,
    )
    # Website-only evidence additions; preserve the approved standalone PDFs.
    editorial = editorial.replace(
        'Wrocław. Advised sales teams and shaped cognitive and AI solutions for enterprise customers — the presales side of AI, before most enterprises had an AI strategy.',
        'Wrocław. Led client-facing technology engagements and AI &amp; Cloud teams. Accountable for project performance, scope, cost, schedules, contractual deliverables and resources; advised sales teams on cognitive and AI solutions for enterprise customers.',
        1,
    )
    editorial = editorial.replace(
        '<li><span class="xp-val neutral">Presales</span>',
        '<li><span class="xp-val neutral">Delivery</span><p>Managed client communication, risks, change controls and resource allocation, including subcontractors; maintained RAID logs for data-center migration waves. Developed customer-facing infrastructure cost cases. <a href="?page=impact&amp;chapter=client-engagement-delivery" target="_self">Read the delivery case →</a></p></li><li><span class="xp-val neutral">Presales</span>',
        1,
    )
    quick = (
        '<div class="profile-quick-actions" data-analytics-section="profile-quick-actions">'
        '<a class="btn primary profile-action" href="#cv-downloads" target="_self" '
        'data-hq-event="cv_choices_profile_shortcut">Download my CV ↓</a>'
        '<a class="btn ghost profile-action" href="#contact-pathways" target="_self" '
        'data-hq-event="contact_profile_shortcut">Get in touch ↓</a>'
        '<a class="btn ghost profile-action" href="?page=impact&amp;chapter=cases" '
        'target="_self" data-hq-event="impact_contact_cases">Leadership cases →</a></div>'
    )
    # Website-specific insertions, not edits to the approved standalone artifact.
    hero_marker = '    </div>\n    <div class="portrait-frame">'
    if editorial.count(hero_marker) != 1 or editorial.count("<!-- THESIS -->") != 1 or editorial.count("<!-- CLOSE -->") != 1:
        raise ValueError("Editorial master structure changed; review integration anchors.")
    editorial = editorial.replace(hero_marker, quick + "\n" + hero_marker, 1)
    # On the website itself, direct email is more useful than a self-link.
    editorial = editorial.replace(
        '<a href="https://jairribeiro.com/?source=cv">jairribeiro.com</a>',
        f'<a href="mailto:{escape(EMAIL, quote=True)}" data-hq-event="email_contact_hero">{escape(EMAIL)}</a>',
        1,
    )
    # Put the three CV formats before the scale figures. Preserve the editorial PDF.
    ledger_position = editorial.index('<section class="ledger"')
    editorial = editorial[:ledger_position] + _download_section() + editorial[ledger_position:]
    editorial = editorial.replace('aria-label="Scale of impact"', 'aria-label="Experience in context"', 1)
    editorial = editorial.split("<!-- CLOSE -->", 1)[0] + _career_fit() + _contact_close() + "</div>"
    contact_footer = footer()
    return nav("contact") + _EDITORIAL_CONTACT_CSS + '<main data-unified-profile="contact-cv">' + editorial + "</main>" + contact_footer

"""Shared portfolio shell for the native Streamlit reader experience.

This page keeps the genuine Streamlit forms and file download controls, but
reuses the portfolio's actual navigation, footer, typography and color system.
Staging navigation points back to the public portfolio because its standalone
launcher renders only the reader flow, regardless of ?page.
"""
from __future__ import annotations

from site_assets import READERS_EMAIL
from site_components import footer, nav
from about_next_navigation import portfolio_next_navigation
from work_value_navigation import studio_navigation
from site_image_styles import IMAGE_CSS
from site_styles import CSS
from site_embedded_mobile import support_masked_mobile_media
BASE_URL = "https://jairribeiro.com"  # Branded public address for staging back-links.


READER_SHELL_CSS = r"""
<style>
/* Reader membership: an editorial experience within the shared portfolio. */
[data-testid="stAppViewContainer"] {background:#f3f0e9!important}
[data-testid="stHeader"],[data-testid="stToolbar"] {display:none!important}
[data-testid="stMainBlockContainer"],.block-container {
  width:100%!important;max-width:none!important;padding:0!important
}
[data-testid="stVerticalBlock"] {gap:0!important}
.reader-shell .reader-hero {
  padding:62px 0 72px;overflow:hidden;
  background:linear-gradient(132deg,#11283d 0%,#192d42 60%,#26394b 100%)
}
.reader-shell .reader-hero-grid {
  display:grid;grid-template-columns:minmax(0,1.16fr) minmax(275px,.84fr);
  gap:clamp(34px,5vw,75px);align-items:center
}
.reader-shell .reader-hero-main {min-width:0}
.reader-shell .reader-crumb {
  display:flex;gap:9px;align-items:center;flex-wrap:wrap;margin:0 0 28px;
  color:#e3b38f;font:750 11px/1.55 Arial,sans-serif;letter-spacing:.035em
}
.reader-shell .reader-crumb a {text-decoration:none;color:#e3b38f!important}
.reader-shell .reader-crumb a:hover{text-decoration:underline;text-underline-offset:3px}
.reader-shell .reader-hero-kicker {
  display:block;margin:0 0 13px;color:#eab990;
  font:800 10px/1.5 Arial,sans-serif;letter-spacing:.17em;text-transform:uppercase
}
.reader-shell .reader-hero h1 {
  max-width:730px;margin:0;color:#fff;
  font:500 clamp(40px,5.2vw,68px)/1.07 Georgia,serif;
  letter-spacing:-.038em;text-wrap:balance
}
.reader-shell .reader-hero p.reader-intro {
  max-width:630px;margin:22px 0 0;color:#e0e4e8;
  font:400 clamp(15px,1.35vw,17px)/1.75 Arial,sans-serif
}
.reader-shell .reader-hero-support {
  margin-top:22px!important;color:#b8c9d7!important;
  font:500 12px/1.65 Arial,sans-serif!important
}
.reader-shell .reader-hero-actions {
  display:flex;align-items:center;flex-wrap:wrap;gap:14px 22px;margin-top:24px
}
.reader-shell .reader-hero-join {
  display:inline-flex;align-items:center;justify-content:center;
  min-height:46px;padding:12px 20px;
  background:#e9bc99;color:#172d40!important;
  font:800 13px/1.4 Arial,sans-serif;text-decoration:none!important
}
.reader-shell .reader-hero-join:hover {background:#f5d0b2}
.reader-shell .reader-hero-link {
  display:inline-flex;align-items:center;gap:8px;
  padding-bottom:4px;border-bottom:1px solid rgba(234,185,144,.6);
  color:#f2bf9c!important;text-decoration:none!important;
  font:750 12px/1.5 Arial,sans-serif
}
.reader-shell .reader-hero-link:hover {
  color:#fff!important;border-color:#fff
}
.reader-shell .reader-hero-benefits {
  min-width:0;padding:4px 0 4px 32px;border-left:1px solid rgba(245,235,223,.24)
}
.reader-shell .reader-benefits-label {
  display:block;margin-bottom:12px;color:#eab990;
  font:800 10px/1.5 Arial,sans-serif;letter-spacing:.17em;text-transform:uppercase
}
.reader-shell .reader-benefit {
  display:grid;grid-template-columns:24px minmax(0,1fr);gap:13px;
  padding:16px 0 18px;border-bottom:1px solid rgba(255,255,255,.15)
}
.reader-shell .reader-benefit:last-child {border-bottom:0;padding-bottom:5px}
.reader-shell .reader-benefit-index {
  color:#d5a881;font:700 11px/1.6 Arial,sans-serif
}
.reader-shell .reader-benefit strong {
  display:block;margin:0 0 5px;color:#fff;
  font:500 clamp(17px,1.7vw,21px)/1.25 Georgia,serif
}
.reader-shell .reader-benefit p {
  margin:0!important;max-width:34ch;color:#bdc9d4!important;
  font:400 12px/1.65 Arial,sans-serif!important
}
/* The Streamlit form is a continuation of the editorial page, not an app
   dashboard nested inside a second card. All inputs retain native semantics. */
.st-key-reader_flow {
  position:relative;z-index:1;
  width:min(900px,calc(100% - 44px));max-width:900px!important;
  margin:-29px auto 76px!important;padding:38px clamp(24px,4.2vw,52px) 37px!important;
  border:1px solid #ddd4c7;border-top:3px solid #aa7654;
  border-radius:0!important;background:#fffdf9;
  box-shadow:0 19px 49px rgba(15,30,45,.09);color:#192c3e
}
.st-key-reader_flow [data-testid="stVerticalBlock"]{gap:12px!important}
.st-key-reader_flow .reader-join-heading {
  max-width:730px;padding-bottom:17px;border-bottom:1px solid #e5dfd5;
  margin-bottom:5px
}
.st-key-reader_flow .reader-join-eyebrow {
  display:block;margin-bottom:10px;color:#975e3d;
  font:800 10px/1.4 Arial,sans-serif;letter-spacing:.16em;text-transform:uppercase
}
.st-key-reader_flow .reader-join-heading h2 {
  margin:0 0 11px;color:#1c3143;
  font:500 clamp(32px,3.8vw,43px)/1.14 Georgia,serif;
  letter-spacing:-.025em
}
.st-key-reader_flow .reader-join-heading p {
  max-width:660px;margin:0;color:#485565;
  font:400 15px/1.72 Arial,sans-serif
}
.st-key-reader_flow h3 {
  font:500 clamp(28px,3vw,36px)/1.2 Georgia,serif!important;
  letter-spacing:-.018em!important;color:#1b3041!important
}
.st-key-reader_flow p,.st-key-reader_flow label {
  color:#475563;line-height:1.65
}
.st-key-reader_flow [data-testid="stRadio"] {
  margin:4px 0;padding:10px 14px;border:1px solid #e1d9cf;background:#f7f3ed
}
.st-key-reader_flow [data-testid="stRadio"] label {color:#273746!important}
.st-key-reader_flow [data-testid="stForm"] {
  border:0!important;border-radius:0!important;background:transparent!important;
  padding:13px 0 0!important
}
.st-key-reader_flow [data-testid="stWidgetLabel"] p {
  font-size:13px!important;font-weight:750!important;color:#24374a!important
}
.st-key-reader_flow [data-testid="stTextInput"] input {
  min-height:48px;background:#fff!important;border:1px solid #cfc6ba!important;
  color:#1b2936!important;border-radius:2px!important
}
.st-key-reader_flow [data-testid="stTextInput"] input:focus {
  border-color:#946346!important;box-shadow:0 0 0 2px rgba(148,99,70,.14)!important
}
.st-key-reader_flow [data-testid="stFormSubmitButton"] {width:100%}
.st-key-reader_flow [data-testid="stFormSubmitButton"] button[kind="primary"],
.st-key-reader_flow [data-testid="stButton"] button[kind="primary"],
.st-key-reader_flow [data-testid="stDownloadButton"] button[kind="primary"] {
  background:#19364c!important;border:1px solid #19364c!important;
  color:#fff!important;font-weight:750!important;border-radius:2px!important;
  min-height:49px
}
.st-key-reader_flow [data-testid="stFormSubmitButton"] button[kind="primary"] {
  width:100%!important;font-size:14px!important;letter-spacing:.005em
}
.st-key-reader_flow [data-testid="stFormSubmitButton"] button:hover,
.st-key-reader_flow [data-testid="stDownloadButton"] button:hover {
  filter:brightness(1.14)
}
.st-key-reader_flow [data-testid="stCaptionContainer"] p {
  color:#596676!important;font-size:12px!important;line-height:1.65!important
}
.st-key-reader_flow [data-testid="stDivider"]{margin:12px 0!important}
.st-key-reader_flow [data-testid="stAlert"]{border-radius:2px!important}
.st-key-reader_flow [data-testid="stSelectbox"]{max-width:100%}
.st-key-reader_flow .reader-publication-link {margin:3px 0 19px}
.st-key-reader_flow .reader-publication-link a {
  display:inline-flex;min-height:41px;align-items:center;
  color:#854a2a!important;font-size:12px;font-weight:800;
  text-decoration:none!important;border-bottom:1px solid rgba(184,97,52,.45)
}
.st-key-reader_flow .reader-publication-link a:hover {
  color:#b86134!important;border-bottom-color:#b86134
}
.reader-shell-footer footer.footer {display:block!important}
.reader-shell-footer {width:100%}
.reader-shell-footer .reader-account-help {
  text-align:center;background:#f1ece4;color:#384a57;
  padding:17px 20px;font:500 13px/1.65 Arial,sans-serif
}
.reader-shell-footer .reader-account-help a {
  color:#a65d39!important;text-decoration:underline;font-weight:750
}
@media(max-width:900px) {
  .reader-shell .reader-hero-grid {grid-template-columns:minmax(0,1fr);gap:29px}
  .reader-shell .reader-hero-benefits {
    padding:18px 0 0;border-left:0;border-top:1px solid rgba(245,235,223,.24)
  }
  .reader-shell .reader-hero-benefits .reader-benefits-list {
    display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:17px
  }
  .reader-shell .reader-benefit {
    grid-template-columns:1fr;gap:5px;padding:10px 0;border-bottom:0
  }
}
@media(max-width:650px) {
  .reader-shell .reader-hero {padding:37px 0 55px}
  .reader-shell .reader-hero h1 {font-size:clamp(37px,9vw,47px)}
  .reader-shell .reader-crumb {margin-bottom:23px}
  .reader-shell .reader-hero-actions {align-items:flex-start;flex-direction:column;gap:11px}
  .reader-shell .reader-hero-benefits .reader-benefits-list {
    grid-template-columns:minmax(0,1fr);gap:0
  }
  .reader-shell .reader-benefit {
    grid-template-columns:23px minmax(0,1fr);gap:10px;
    border-bottom:1px solid rgba(255,255,255,.14);padding:13px 0
  }
  .reader-shell .reader-benefit:last-child {border-bottom:0}
  .st-key-reader_flow {
    width:calc(100% - 28px)!important;margin:-18px auto 42px!important;
    padding:26px 20px 30px!important
  }
  .st-key-reader_flow [data-testid="stRadio"] {padding:10px 11px}
  .st-key-reader_flow [data-testid="stForm"]{padding:7px 0 0!important}
}
@media(prefers-reduced-motion:reduce) {
  .reader-shell .reader-hero-link {transition:none}
}

/* Signed-in reader workspace: a members' editorial service, not a data table. */
.st-key-reader_flow:has([data-testid="stTabs"]) {
  width:min(1080px,calc(100% - 44px))!important;max-width:1080px!important;
  padding:clamp(25px,4vw,48px)!important;border-top-color:#c69a75
}
.st-key-reader_flow .reader-member-welcome {padding:0 0 14px}
.st-key-reader_flow .reader-member-eyebrow {
  display:block;margin:0 0 11px;color:#9d6443;
  font:800 10px/1.5 Arial,sans-serif;letter-spacing:.15em;text-transform:uppercase
}
.st-key-reader_flow .reader-member-welcome h2 {
  margin:0 0 12px;color:#192f43;
  font:500 clamp(31px,4vw,46px)/1.13 Georgia,serif;
  letter-spacing:-.03em;text-wrap:balance
}
.st-key-reader_flow .reader-member-welcome p {
  max-width:760px;margin:0!important;color:#4e5e6b!important;
  font:400 15px/1.75 Arial,sans-serif
}
.st-key-reader_flow .reader-member-stats {
  display:grid;grid-template-columns:repeat(3,minmax(0,1fr));
  margin:15px 0 8px;padding:15px 0;
  border-top:1px solid #e4dbcf;border-bottom:1px solid #e4dbcf
}
.st-key-reader_flow .reader-member-stat {padding:4px 24px;border-right:1px solid #e4dbcf}
.st-key-reader_flow .reader-member-stat:first-child {padding-left:0}
.st-key-reader_flow .reader-member-stat:last-child {border-right:0;padding-right:0}
.st-key-reader_flow .reader-member-number {
  display:block;color:#1a3449;
  font:500 clamp(27px,3.4vw,36px)/1 Georgia,serif;letter-spacing:-.02em
}
.st-key-reader_flow .reader-member-stat-label {
  display:block;margin-top:9px;color:#586371;
  font:700 11px/1.45 Arial,sans-serif
}
.st-key-reader_flow .reader-member-help {
  margin:0!important;color:#62717c!important;
  font:400 12px/1.6 Arial,sans-serif!important
}
/* Discoverable, high-contrast navigation on desktop and mobile.
   Streamlit maintains the actual keyboard-accessible tab behavior. */
.st-key-reader_flow [data-testid="stTabs"] {
  margin-top:14px;min-width:0
}
.st-key-reader_flow [data-testid="stTabs"] [data-baseweb="tab-list"] {
  display:flex;flex-wrap:nowrap;gap:7px;overflow-x:auto;
  padding:7px 0 12px;scrollbar-width:thin;scrollbar-color:#b7a899 transparent;
  border-bottom:1px solid #dbd2c8
}
.st-key-reader_flow [data-testid="stTabs"] [role="tab"] {
  flex:0 0 auto;box-sizing:border-box;
  min-height:49px;min-width:115px;padding:13px 16px;margin:0!important;
  border:1px solid #d8cec1!important;border-radius:3px!important;
  background:#f7f2ea!important;color:#283c4f!important;
  font:750 13px/1.35 Arial,sans-serif!important;
  white-space:nowrap;transition:background .15s,border-color .15s,color .15s
}
.st-key-reader_flow [data-testid="stTabs"] [role="tab"]:hover {
  background:#e8e0d5!important;border-color:#b19b84!important
}
.st-key-reader_flow [data-testid="stTabs"] [role="tab"][aria-selected="true"] {
  background:#1b3549!important;border-color:#1b3549!important;
  color:#fff!important;box-shadow:0 3px 11px rgba(22,42,60,.13)
}
.st-key-reader_flow [data-testid="stTabs"] [role="tab"][aria-selected="true"] * {color:#fff!important}
.st-key-reader_flow [data-testid="stTabs"] [role="tab"]:focus-visible {
  outline:3px solid #ad754d!important;outline-offset:2px
}
.st-key-reader_flow [data-testid="stTabs"] [data-baseweb="tab-highlight"],
.st-key-reader_flow [data-testid="stTabs"] [data-baseweb="tab-border"] {display:none!important}
.st-key-reader_flow [data-testid="stTabs"] [role="tabpanel"] {
  padding:27px 1px 8px;min-width:0
}
.st-key-reader_flow .reader-section-header {
  padding:4px 0 24px;margin-bottom:11px;
  border-bottom:1px solid #e8dfd4
}
.st-key-reader_flow .reader-section-kicker {
  display:block;margin:0 0 7px;color:#996341;
  font:800 10px/1.5 Arial,sans-serif;letter-spacing:.15em;text-transform:uppercase
}
.st-key-reader_flow .reader-section-header h3 {
  margin:0 0 10px!important;color:#193347!important;
  font:500 clamp(26px,3.2vw,36px)/1.16 Georgia,serif!important;
  letter-spacing:-.025em!important
}
.st-key-reader_flow .reader-section-header p {
  margin:0!important;color:#566573!important;
  font:400 14px/1.7 Arial,sans-serif!important;max-width:76ch
}
.st-key-reader_flow [class*="st-key-reader_edition_"],
.st-key-reader_flow [class*="st-key-reader_resource_"] {
  padding:clamp(17px,2.3vw,25px)!important;margin:7px 0 14px!important;
  border:1px solid #dcd3c6!important;border-radius:4px!important;
  background:#fffefa!important;box-shadow:0 5px 18px rgba(20,39,54,.045)
}
.st-key-reader_flow [class*="st-key-reader_edition_"] h4,
.st-key-reader_flow [class*="st-key-reader_resource_"] h4 {
  color:#172f43!important;font:500 clamp(21px,2.3vw,27px)/1.22 Georgia,serif!important;
  letter-spacing:-.015em!important
}
.st-key-reader_flow [class*="st-key-reader_edition_"] p,
.st-key-reader_flow [class*="st-key-reader_resource_"] p {color:#506071!important;line-height:1.65}
.st-key-reader_flow [data-testid="stTabs"] [data-testid="stButton"] button {
  min-height:43px;border-radius:3px!important;font-weight:750!important
}
/* Keep the established member layout; correct only the main reading action. */
.st-key-reader_flow [data-testid="stTabs"] [data-testid="stButton"] button[kind="primary"] {
  background:#b86134!important;border-color:#b86134!important;color:#fff!important
}
.st-key-reader_flow [data-testid="stTabs"] [data-testid="stButton"] button[kind="primary"] p {
  color:#fff!important;font-weight:800!important;opacity:1!important
}
.st-key-reader_flow [data-testid="stTabs"] [data-testid="stButton"] button[kind="secondary"] {
  color:#1b394d!important;background:#fffefa!important;
  border:1px solid #9dafb9!important
}
.st-key-reader_flow [data-testid="stTabs"] [data-testid="stButton"] button[kind="secondary"]:hover {
  background:#f1f5f6!important;border-color:#1b394d!important
}
.st-key-reader_flow [data-testid="stTabs"] [data-testid="stTextInput"] input,
.st-key-reader_flow [data-testid="stTabs"] [data-testid="stSelectbox"] > div {
  min-height:45px!important
}
.st-key-reader_flow [data-testid="stTabs"] [data-testid="stDataFrame"] {
  border:1px solid #e1d7cc;border-radius:3px;overflow:hidden
}
/* Member account summary and mobile collection affordance. */
.st-key-reader_flow .reader-account-summary {
  display:grid;grid-template-columns:repeat(3,minmax(0,1fr));
  gap:0;margin:5px 0 24px;padding:21px 0;
  border-top:1px solid #dfd5c9;border-bottom:1px solid #dfd5c9;
  background:#faf7f1
}
.st-key-reader_flow .reader-account-summary>div {
  display:flex;flex-direction:column;gap:6px;
  min-width:0;padding:0 20px;border-right:1px solid #e2d8cc
}
.st-key-reader_flow .reader-account-summary>div:last-child {border-right:0}
.st-key-reader_flow .reader-account-summary span {
  color:#986441;font:800 10px/1.4 Arial,sans-serif;letter-spacing:.1em
}
.st-key-reader_flow .reader-account-summary strong {
  overflow-wrap:anywhere;color:#19364a;
  font:600 14px/1.4 Arial,sans-serif
}
.st-key-reader_flow .reader-account-summary small {
  color:#68717b;font:400 11px/1.5 Arial,sans-serif
}
.st-key-reader_flow .reader-tab-hint {display:none}
/* Hide Streamlit's platform footer but preserve the real portfolio footer. */
[data-testid="stFooter"],[data-testid="stDecoration"],footer:not(.footer) {display:none!important}
.reader-shell-footer footer.footer {display:block!important}
@media(max-width:700px) {
  .st-key-reader_flow .reader-tab-hint {
    display:flex;justify-content:space-between;gap:8px;
    color:#566574;font:650 11px/1.4 Arial,sans-serif;
    margin:12px 0 1px
  }
  .st-key-reader_flow .reader-tab-hint span {color:#996341}
  .st-key-reader_flow .reader-account-summary {grid-template-columns:minmax(0,1fr);padding:6px 0}
  .st-key-reader_flow .reader-account-summary>div {
    padding:13px 16px;border-right:0;border-bottom:1px solid #e2d8cc
  }
  .st-key-reader_flow .reader-account-summary>div:last-child {border-bottom:0}
  .st-key-reader_flow:has([data-testid="stTabs"]) {
    width:calc(100% - 26px)!important;padding:24px 17px 29px!important
  }
  .st-key-reader_flow .reader-member-stats {gap:0}
  .st-key-reader_flow .reader-member-stat {padding:2px 10px}
  .st-key-reader_flow .reader-member-stat-label {font-size:10px}
  .st-key-reader_flow [data-testid="stTabs"] [role="tab"] {
    min-width:105px;min-height:46px;padding:12px 14px;font-size:12px!important
  }
  .st-key-reader_flow [data-testid="stTabs"] [role="tabpanel"] {padding-top:20px}
}
@media(max-width:410px) {
  .st-key-reader_flow .reader-member-stats {
    grid-template-columns:repeat(3,minmax(0,1fr));padding:12px 0
  }
  .st-key-reader_flow .reader-member-number {font-size:27px}
  .st-key-reader_flow .reader-member-stat-label {font-size:10px;line-height:1.4}
}
@media(prefers-reduced-motion:reduce) {
  .st-key-reader_flow [data-testid="stTabs"] [role="tab"] {transition:none}
}


/* Focused handbook download: match the public handbook palette and keep
   native authenticated widgets inside the phone-sized editorial canvas. */
.st-key-reader_flow:has(.reader-handbook-focus){
  box-sizing:border-box!important;min-width:0!important;
  width:min(820px,calc(100% - 32px))!important;max-width:820px!important;
  border-top-color:#006961;background:#fcfbf7;
}
.st-key-reader_flow:has(.reader-handbook-focus) :is([data-testid="stVerticalBlock"],[data-testid="stElementContainer"],[data-testid="stColumn"],[data-testid="stHorizontalBlock"]){
  min-width:0!important;max-width:100%!important;box-sizing:border-box!important
}
.reader-handbook-focus{display:grid;grid-template-columns:112px minmax(0,1fr);gap:22px;align-items:center;padding:18px 0;border-block:1px solid #d5dfd9}
.reader-handbook-focus img{display:block;width:100%;height:auto;box-shadow:3px 6px 12px #10283133}
.reader-handbook-focus h2{font:500 clamp(24px,3vw,34px)/1.15 Georgia,serif!important;color:#102831!important;margin:6px 0!important;overflow-wrap:anywhere}
.reader-handbook-focus p{font:400 14px/1.5 Arial,sans-serif!important;color:#475b60!important;margin:6px 0!important}
.reader-hb-kicker{font:750 10px/1.5 Arial,sans-serif;color:#006961;letter-spacing:.1em}
.st-key-reader_flow:has(.reader-handbook-focus) [data-testid="stCaptionContainer"] p{overflow-wrap:anywhere;color:#475b60!important}
.st-key-reader_flow:has(.reader-handbook-focus) :is([data-testid="stButton"],[data-testid="stDownloadButton"]) button{
  box-sizing:border-box!important;max-width:100%!important;min-width:0!important;min-height:44px!important;
  padding:10px 15px!important;white-space:normal!important;border-radius:6px!important;
}
.st-key-reader_flow:has(.reader-handbook-focus) :is([data-testid="stButton"],[data-testid="stDownloadButton"]) button[kind="primary"]{
  background:#102831!important;border-color:#102831!important;color:#fff!important
}
.st-key-reader_flow:has(.reader-handbook-focus) :is([data-testid="stButton"],[data-testid="stDownloadButton"]) button[kind="primary"] :is(p,span){
  color:#fff!important;opacity:1!important;font-size:14px!important
}
.st-key-reader_flow:has(.reader-handbook-focus) button[kind="primary"]:disabled{background:#dce5e1!important;border-color:#dce5e1!important;color:#475b60!important}
.st-key-reader_flow:has(.reader-handbook-focus) button[kind="primary"]:disabled :is(p,span){color:#475b60!important}
.st-key-reader_flow:has(.reader-handbook-focus) a{color:#006961!important;overflow-wrap:anywhere}
@media(max-width:650px){
  .st-key-reader_flow:has(.reader-handbook-focus){width:calc(100% - 24px)!important;padding:18px 15px 24px!important}
  .st-key-reader_flow:has(.reader-handbook-focus) [data-testid="stHorizontalBlock"]{flex-wrap:wrap!important;gap:8px!important}
  .st-key-reader_flow:has(.reader-handbook-focus) [data-testid="stColumn"]{flex:1 1 100%!important;width:100%!important}
  .reader-handbook-focus{grid-template-columns:76px minmax(0,1fr);gap:12px}
  .reader-handbook-focus h2{font-size:23px!important}
  .st-key-reader_flow:has(.reader-handbook-focus) :is([data-testid="stButton"],[data-testid="stDownloadButton"]) button{width:100%!important}
}
</style>
"""


def _portfolio_link(page: str, *, staging: bool) -> str:
    if staging:
        return BASE_URL.rstrip("/") + "/?page=" + page
    return "?page=" + page


def reader_header(*, staging: bool = False, methodology: bool = False, handbook_title: str = "") -> str:
    """Portfolio-native executive library front door; account-aware copy."""
    import streamlit as st

    top = nav("thinking")
    if staging:
        # Staging only hosts the reader page. Back-links go to the real portfolio.
        top = top.replace('href="?page=', 'href="' + BASE_URL.rstrip("/") + '/?page=')
    thinking = _portfolio_link("thinking", staging=staging)
    briefings = _portfolio_link("briefings", staging=staging)
    handbooks = _portfolio_link("handbooks", staging=staging)
    is_member = isinstance(st.session_state.get("reader_native_session"), dict)

    if methodology:
        product = _portfolio_link("work-value-loop", staging=staging)
        title = "AI Decision Studio"
        intro = (
            "Your private business improvement workspace. Save assessments, plan actions, record "
            "evidence, review actual outcomes and prepare decisions when needed."
            if is_member else
            "Start with a public assessment and use the question-mark tips when a field is unfamiliar. Create a free Reader account or sign in to continue your work. Optional temporary draft transfer expires after 24 hours; review and explicitly save your plan after verification. Use My improvements for ongoing work and the full Workbench for formal review."
        )
        return (
            support_masked_mobile_media(CSS + IMAGE_CSS + READER_SHELL_CSS + """
<style>
.reader-shell .reader-hero.wvl-portfolio-hero{display:block!important;visibility:visible!important;padding:30px 0 42px;background:#132d43!important;color:#fff!important}
.reader-shell .wvl-portfolio-hero h1{font-size:clamp(34px,4.2vw,54px);max-width:100%;color:#fff!important}
.reader-shell .wvl-portfolio-hero .reader-crumb{margin-bottom:15px}
.reader-shell .wvl-portfolio-hero p.reader-intro{margin:12px 0 0;max-width:85ch;color:#e0e4e8!important}
.reader-shell .wvl-portfolio-hero .reader-hero-actions{margin-top:16px}
.st-key-reader_flow:has(.st-key-wvl_member_controls){width:min(1240px,calc(100% - 44px))!important;max-width:1240px!important;margin:-15px auto 42px!important;padding:clamp(16px,2.4vw,32px)!important}
.st-key-reader_flow:has(.st-key-wvl_member_controls) [data-testid="stCustomComponentV1"]{min-width:0;width:100%}
.st-key-reader_flow .st-key-wvl_member_controls button[kind="primary"]{background:#19364c!important;border-color:#19364c!important;color:#fff!important}
.st-key-reader_flow .st-key-wvl_member_controls button[kind="primary"] p,.st-key-reader_flow .st-key-wvl_member_controls button[kind="primary"] span{color:#fff!important;opacity:1!important}
.st-key-reader_flow .st-key-wvl_member_controls button[kind="secondary"]{background:#fffdf9!important;color:#173149!important;border:1px solid #9aabb7!important}
.st-key-reader_flow .st-key-wvl_member_controls button[kind="secondary"] p,.st-key-reader_flow .st-key-wvl_member_controls button[kind="secondary"] span{color:#173149!important;opacity:1!important}
.st-key-reader_flow .st-key-wvl_member_controls [role="radiogroup"]{flex-wrap:wrap!important;gap:8px 14px!important}
.st-key-reader_flow .st-key-wvl_member_controls [role="radiogroup"] label{min-height:44px;align-items:center}
.st-key-reader_flow .st-key-wvl_member_controls{min-width:0}
.st-key-reader_flow .st-key-wvl_member_controls [data-testid="stHorizontalBlock"]{min-width:0}

@media(max-width:650px){.reader-shell .reader-hero.wvl-portfolio-hero{padding:24px 0 32px}.st-key-reader_flow:has(.st-key-wvl_member_controls){width:calc(100% - 16px)!important;padding:12px!important;margin:-8px auto 28px!important}}
</style>""")
            + '<div class="site reader-shell">' + top
            + '<section class="pagehero reader-hero wvl-portfolio-hero" aria-label="AI Decision Studio workspace" data-analytics-section="wvl-member-hero"><div class="container">'
            + '<nav class="reader-crumb" aria-label="Breadcrumb">'
            + f'<a href="{product}" target="_self">AI Decision Studio</a><span aria-hidden="true">/</span>'
            + '<span aria-current="page">Workspace</span></nav>'
            + '<span class="reader-hero-kicker">AI PROCESS DECISION TOOLKIT · BY JAIR RIBEIRO</span>'
            + '<h1>' + title + '</h1><p class="reader-intro">' + intro + '</p>'
            + ('<div class="reader-hero-actions"><a class="reader-hero-join" href="#reader-access">Open workspace ↓</a></div>' if not is_member else '')
            + '</div></section></div>'
            + studio_navigation("workspace")
        )

    if handbook_title:
        headline = "Download the complete handbook."
        intro = (
            handbook_title + (" — The State of AI in Sweden, December 2026. "
                              if handbook_title in ("Banking, Finance & Insurance", "Professional & Business Services", "Public Services & Healthcare") else
                              " — The State of AI in Sweden, 2027 Executive Handbooks. ")
            + ("Your verified reader account includes the complete PDF."
               if is_member else
               "Create a free reader account or sign in to download the complete PDF. "
               "The free preview remains available to everyone.")
        )
        context = "EXECUTIVE HANDBOOKS · FULL EDITION"
        benefit_heading = "INCLUDED IN YOUR FREE ACCOUNT"
        benefits = (
            ("01", "Complete handbooks", "Explore AI adoption across Swedish sectors, with linked research and Jair Ribeiro’s outlook for 2027."),
            ("02", "New editorial editions", "Read the latest articles, Executive AI Briefings and Weekly AI."),
            ("03", "One verified account", "No payment or newsletter subscription is required."),
        )
    elif is_member:
        headline = "Your reading, in one place."
        intro = (
            "Download complete Executive Handbooks and return to full Executive AI Briefings, "
            "current Premium Articles and Weekly AI. Your saved editions, PDF history and reader profile "
            "are available below."
        )
        context = "YOUR PERSONAL READING SPACE"
        benefit_heading = "EXPLORE YOUR LIBRARY"
        benefits = (
            ("01", "Complete briefings", "Read the full executive perspectives and the decisions they examine."),
            ("02", "Current analysis", "Return to Premium Articles and the latest Weekly AI edition."),
            ("03", "Your collection", "Revisit saved briefings and downloadable infographics, where available."),
        )
    else:
        headline = "Register for free for immediate editorial access."
        intro = (
            "Older editorial editions are open to everyone. Create a free reader account to "
            "read new Executive AI Briefings, current articles and the latest Weekly AI, "
            "and download complete Executive Handbooks. No payment is required."
        )
        context = "READER LIBRARY · FREE TO JOIN"
        benefit_heading = "WHAT YOU CAN WORK WITH"
        benefits = (
            ("01", "Decision-focused briefings",
             "Read the full reasoning, decision criteria and accountability behind each briefing."),
            ("02", "Deeper editorial analysis",
             "Access complete current articles and the latest Weekly AI analysis, beyond the public previews."),
            ("03", "Original decision visuals",
             "Use available A4 briefing infographics to structure a discussion or revisit a decision."),
        )

    from html import escape
    benefits_markup = "".join(
        '<div class="reader-benefit"><span class="reader-benefit-index">'
        + escape(number) + '</span><div><strong>' + escape(title)
        + '</strong><p>' + escape(detail) + '</p></div></div>'
        for number, title, detail in benefits
    )
    return (
        # The branded URL can be an iframe reporting ~980 CSS pixels on a phone.
        # Convert every Reader (including native form) mobile breakpoint to
        # accept the physical device width, as the public portfolio already does.
        support_masked_mobile_media(CSS + IMAGE_CSS + READER_SHELL_CSS)
        + '<div class="site reader-shell">' + top
        + '<main><section class="pagehero reader-hero" data-analytics-section="reader-premium-hero"><div class="container">'
        + '<div class="reader-crumb" aria-label="Breadcrumb">'
        + f'<a href="{thinking}" target="_self">Thinking</a>'
        + '<span aria-hidden="true">/</span>'
        + (f'<a href="{handbooks}" target="_self">Executive Handbooks</a>' if handbook_title
           else f'<a href="{briefings}" target="_self">Executive AI Briefings</a>')
        + '<span aria-hidden="true">/</span><span>Reader library</span></div>'
        + '<div class="reader-hero-grid">'
        + '<div class="reader-hero-main">'
        + '<span class="reader-hero-kicker">' + escape(context) + '</span>'
        + '<h1>' + escape(headline) + '</h1>'
        + '<p class="reader-intro">' + escape(intro) + '</p>'
        + (('<p class="reader-hero-support">Sector evidence, published research '
           'and an enterprise AI leadership perspective.</p>' if handbook_title else
           '<p class="reader-hero-support">Grounded in enterprise AI and Data '
           'leadership, governance and adoption experience.</p>') if not is_member else '')
        + '<div class="reader-hero-actions">'
        + '<a class="reader-hero-join" href="#reader-access" data-hq-event="reader_premium_hero_access">'
        + ('Open my library' if is_member else 'Register for free')
        + ' <span aria-hidden="true">→</span></a>'
        + (f'<a class="reader-hero-link" href="{handbooks}" target="_self" data-hq-event="reader_handbook_hero_preview">'
           'Back to free handbook previews <span aria-hidden="true">→</span></a>' if handbook_title
           else f'<a class="reader-hero-link" href="{briefings}" target="_self" data-hq-event="reader_premium_hero_preview">'
           'Preview the Executive AI Briefings <span aria-hidden="true">→</span></a>')
        + '</div></div><aside class="reader-hero-benefits" aria-label="Library benefits">'
        + '<span class="reader-benefits-label">' + escape(benefit_heading) + '</span>'
        + '<div class="reader-benefits-list">' + benefits_markup + '</div>'
        + '</aside></div></div></section></main></div>'
    )


def reader_footer(*, methodology: bool = False) -> str:
    support = (
        '<div class="reader-account-help" role="note">'
        'Need help with your reader account or available downloads? '
        f'<a href="mailto:{READERS_EMAIL}">{READERS_EMAIL}</a>'
        '</div>'
    )
    return ('<div class="site reader-shell-footer">' + portfolio_next_navigation("readers")
            + support + footer() + '</div>')


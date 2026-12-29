"""Public-safe, edition-specific Market Signals research landing pages.

This is a read-only publication catalogue. It never queries customer data or
publishes a draft. The approved JSON catalogue is versioned alongside the
site; the protected member reader uses the real frozen Supabase edition slug.
"""
from __future__ import annotations

from datetime import date
from functools import lru_cache
from html import escape
import json
from pathlib import Path
from urllib.parse import urlencode

from market_preview_delivery import preview_href

CATALOG_PATH = Path(__file__).resolve().parents[1] / "data" / "market_signals_publication_history.json"
PUBLIC_ROUTE = "advisory-market-signals"
MEMBER_ROUTE = "advisory-access"


# Explicitly scoped, accessible, no overflow, no branded download buttons
# that falsely imply the private PDF is available to anonymous visitors.
LIBRARY_CSS = """
<style>
.site.ms-library {overflow-x:clip;max-width:100%;background:#f8f6f1}
.site.ms-library * {box-sizing:border-box}
.site.ms-library .container {width:calc(100% - clamp(30px,5vw,88px));max-width:1280px;margin-left:auto;margin-right:auto}
.site.ms-library .msl-hero {background:#12283b;color:#f5f4f0;padding:clamp(48px,7vw,98px) 0}
.site.ms-library .msl-hero--detail {padding:clamp(41px,5vw,75px) 0}
.site.ms-library .msl-eyebrow {color:#b87954;font-size:10px;font-weight:850;letter-spacing:.16em;text-transform:uppercase;line-height:1.55}
.site.ms-library .msl-hero .msl-eyebrow {color:#e6b48f}
.site.ms-library h1 {font:500 clamp(39px,5vw,65px)/1.08 Georgia,serif;letter-spacing:-.03em;color:#fff;max-width:990px;margin:17px 0}
.site.ms-library .msl-hero p {color:#d6e0e8;font-size:clamp(15px,1.35vw,19px);line-height:1.65;max-width:900px;margin:12px 0}
.site.ms-library .msl-hero .msl-muted {font-size:12px;color:#b9c9d4}
.site.ms-library .msl-intro {max-width:900px;font-size:15px;line-height:1.82;color:#435b6c;margin:12px 0 0}
.site.ms-library .msl-section {padding:clamp(43px,6vw,80px) 0;border-bottom:1px solid #e6dfd5}
.site.ms-library .msl-section--white {background:#fffdfa}
.site.ms-library .msl-section--paper {background:#f3efe9}
.site.ms-library .msl-section h2 {font:500 clamp(28px,3.8vw,48px)/1.15 Georgia,serif;color:#1c3448;letter-spacing:-.026em;margin:10px 0 16px}
.site.ms-library .msl-section h3 {color:#1a364b;line-height:1.27;margin:11px 0 13px;font:500 clamp(20px,2.1vw,28px)/1.25 Georgia,serif}
.site.ms-library .msl-action {display:inline-flex;align-items:center;justify-content:center;min-height:44px;background:#d9a681;color:#132b3d!important;padding:12px 18px;font-size:12px;font-weight:850;text-align:center;text-decoration:none!important;line-height:1.45;max-width:100%;border:1px solid #d9a681}
.site.ms-library .msl-action--outline {background:transparent;color:#f5f3ed!important;border-color:#94a3b2}
.site.ms-library .msl-action--ink {background:#193448;color:#fff!important;border-color:#193448}
.site.ms-library .msl-audience .msl-action--outline {border-color:#193448;color:#193448!important}
.site.ms-library .msl-actions .msl-action {box-sizing:border-box;gap:8px}
.site.ms-library .msl-actions .msl-action:hover {text-decoration:underline!important;text-underline-offset:3px}
.site.ms-library .msl-access-note {font-size:13px!important;line-height:1.55!important;margin:13px 0 0!important}
.site.ms-library .msl-more {display:inline-block;font-size:14px;font-weight:700;margin-top:18px;text-decoration:underline;text-underline-offset:4px;color:inherit!important}
.site.ms-library .msl-audience .msl-more {color:#193448!important;align-self:flex-start}
.site.ms-library .msl-action:focus-visible {outline:3px solid #b47955;outline-offset:3px}
.site.ms-library .msl-actions {display:flex;flex-wrap:wrap;gap:12px;margin:25px 0 0}
.site.ms-library .msl-grid {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
.site.ms-library .msl-grid > * {min-width:0}
.site.ms-library .msl-audience {display:flex;flex-direction:column;background:#fffefa;border:1px solid #dcd5cc;border-top:3px solid #b67f5a;padding:clamp(22px,3vw,34px);min-height:320px}
.site.ms-library .msl-audience p {font-size:14px;line-height:1.75;color:#4f6473}
.site.ms-library .msl-audience .msl-actions {margin-top:auto;padding-top:21px}
.site.ms-library .msl-release {padding:24px 0;border-top:1px solid #cfc7bc}

.site.ms-library .msl-release p {font-size:13px;line-height:1.76;color:#4c6071;max-width:850px;margin:10px 0 12px}
.site.ms-library .msl-release h3 {margin:8px 0 7px;font:500 clamp(21px,2.6vw,30px)/1.2 Georgia,serif}
.site.ms-library .msl-release h3 a {color:#19374d!important;text-decoration:none}
.site.ms-library .msl-release h3 a:hover {text-decoration:underline}
.site.ms-library .msl-date {display:inline-block;font-size:11px;font-weight:850;letter-spacing:.1em;color:#9c6545;text-transform:uppercase}
.site.ms-library .msl-facts {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:15px;margin-top:27px}
.site.ms-library .msl-fact {padding:16px 15px;border-top:2px solid #b57a54;background:#fffefb}
.site.ms-library .msl-fact strong {display:block;font:500 clamp(25px,2.8vw,38px)/1.1 Georgia,serif;color:#19374b}
.site.ms-library .msl-fact span {display:block;font-size:11px;color:#526777;line-height:1.6;margin-top:8px}
.site.ms-library .msl-breadcrumb {font-size:12px;color:#bed0de;margin:0 0 21px}
.site.ms-library .msl-breadcrumb a {color:#f2c4a4!important;text-decoration:underline}
.site.ms-library .msl-focus {background:#fffdfa;padding:22px;border-top:2px solid #b67f5a}
.site.ms-library .msl-focus .msl-number {font-size:10px;font-weight:850;letter-spacing:.14em;color:#a67553}
.site.ms-library .msl-focus p {font-size:13px;line-height:1.72;color:#536879;margin:0}
.site.ms-library .msl-focus h3 {font-size:22px}
.site.ms-library .msl-note {border-left:3px solid #b47a56;background:#eeeae2;padding:19px 22px;color:#435869;font-size:13px;line-height:1.82;margin:20px 0}
.site.ms-library .msl-note strong {color:#17394e}
.site.ms-library .msl-final {background:#172f43;padding:31px;color:#f0f3f5}
.site.ms-library .msl-final h3 {color:#fff;margin:7px 0 12px}
.site.ms-library .msl-final p {color:#dae2e8;line-height:1.75}
.site.ms-library details {padding:14px 0;border-bottom:1px solid #d9d3cb;font-size:13px;color:#506372;line-height:1.72}
.site.ms-library summary {color:#24435a;cursor:pointer;font-weight:800}
.site.ms-library .msl-quiet {font-size:12px;line-height:1.65;color:#607384}
@media(max-width:720px),(max-device-width:720px){
 .site.ms-library .msl-grid {grid-template-columns:minmax(0,1fr)}
 .site.ms-library .msl-facts {gap:6px}
 .site.ms-library .msl-fact {padding:12px 9px}
 .site.ms-library .msl-fact strong {font-size:25px}
 .site.ms-library .msl-actions .msl-action {width:100%}
}
@media(max-width:520px),(max-device-width:520px){
 .site.ms-library .msl-facts {grid-template-columns:minmax(0,1fr);gap:8px}
 .site.ms-library .msl-fact {padding:15px 16px}
}
.site.ms-library .msl-front {display:grid;grid-template-columns:1.26fr 1fr;gap:5%;align-items:center}
.site.ms-library .msl-front > * {min-width:0}
.site.ms-library .msl-new {display:inline-block;font-size:clamp(14px,1.35vw,18px);font-weight:750;color:#ffca9f;letter-spacing:.025em;border-bottom:1px solid #b78460;padding-bottom:7px}
.site.ms-library .msl-covers {display:flex;justify-content:center;align-items:center;padding:3% 0}
.site.ms-library .msl-covers a {display:block;width:46%;transform:rotate(-5deg);box-shadow:0 12px 28px #040d1680,0 0 0 1px #ffffff42}
.site.ms-library .msl-covers a+a {transform:rotate(5deg) translateY(3%);margin-left:-5%}
.site.ms-library .msl-covers a:is(:hover,:focus-visible) {z-index:1}
.site.ms-library .msl-covers img,.site.ms-library .msl-pages img {display:block;width:100%;height:auto;aspect-ratio:1/1.414;object-fit:contain}
.site.ms-library .msl-pages {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5%;padding:clamp(10px,1.4vw,20px);background:#edf0ef;margin:18px 0 0}
.site.ms-library .msl-pages a {display:block;min-width:0;text-align:center;color:#233f53!important;text-decoration:none!important;font-size:12px;line-height:1.4;font-weight:700}
.site.ms-library .msl-pages img {background:white;box-shadow:0 2px 3px #162b3b20,0 6px 12px #162b3b18;margin:0 auto 10px}
.site.ms-library .msl-pages a:hover img {box-shadow:0 0 0 2px #af7654,0 6px 12px #162b3b2b}
.site.ms-library :is(.msl-pages,.msl-covers) a:focus-visible {outline:3px solid #c57440;outline-offset:4px}
.site.ms-library .msl-audience .msl-eyebrow,.site.ms-library .msl-date {color:#8e5030}
.site.ms-library .msl-audience h3 {margin-bottom:0;text-wrap:balance}
.site.ms-library .msl-front h1 {text-wrap:balance}
.site.ms-library #msl-archive .msl-intro {margin-bottom:20px}
@media(min-width:721px) and (min-device-width:721px){
 .site.ms-library .msl-audience h3 {min-height:2.5em}
}
.site.ms-library .msl-audience p {margin:14px 0 0}
.site.ms-library .msl-back-issue {padding:16px;background:#fffefa;border:1px solid #dfd7ca}
.site.ms-library .msl-back-issue .msl-more {margin:0;color:#153a51!important}
.site.ms-library .msl-release .msl-grid {margin-top:16px}
.site.ms-library .msl-back-issue .msl-pages {margin-top:12px}
.site.ms-library .msl-section[id] {scroll-margin-top:90px}
@media(max-width:720px),(max-device-width:720px){
 .site.ms-library .msl-front {grid-template-columns:minmax(0,1fr);gap:22px}
 .site.ms-library .msl-covers {max-width:330px;width:86%;margin:auto}
 .site.ms-library .msl-hero {padding:32px 0}
 .site.ms-library .msl-audience {padding:16px}
 .site.ms-library .msl-pages {gap:4%}
 .site.ms-library .msl-pages a {font-size:11px}
}
</style>
"""


def _h(value: object) -> str:
    return escape(str(value if value is not None else ""), quote=True)


@lru_cache(maxsize=1)
def publication_catalogue() -> tuple[dict, ...]:
    """Only records independently listed as published may be shown publicly."""
    source = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    if source.get("schema_version") != "1.0":
        raise ValueError("Unknown Market Signals publication catalogue version.")
    editions = source.get("editions")
    if not isinstance(editions, list) or not editions:
        raise ValueError("Publication history is missing.")
    seen=set()
    validated=[]
    for entry in editions:
        key=str(entry.get("key") or "")
        if key in seen or not key or date.fromisoformat(key).isoformat()!=key:
            raise ValueError("Duplicate or invalid publication date.")
        seen.add(key)
        if entry.get("status") != "published" or not entry.get("edition_slug"):
            raise ValueError("A draft or withdrawn release cannot enter the public catalogue.")
        if entry.get("published_on") != key:
            raise ValueError("Publication date and stable route identifier disagree.")
        perspectives=entry.get("perspectives")
        if not isinstance(perspectives,dict) or "executive" not in perspectives:
            raise ValueError("No signed-off executive page for the public release.")
        if bool(entry.get("jobseeker_version")) != ("jobseeker" in perspectives):
            raise ValueError("An unapproved Jobseeker perspective cannot be advertised.")
        # 16 November was an executive-only founding research record. Every
        # subsequent full Market Signals publication MUST offer both complete
        # independent customer perspectives, never an executive-only release.
        if key != "2026-11-16" and set(perspectives) != {"executive","jobseeker"}:
            raise ValueError("New full publications require two approved reader editions.")
        for persona,content in perspectives.items():
            if persona not in ("executive","jobseeker") or not content.get("title"):
                raise ValueError("Unsupported or incomplete published perspective.")
            for preview in content.get("preview_files",[]):
                path=Path(str(preview.get("path") or ""))
                if not str(path).startswith("static/market-signals/previews/") or ".." in path.parts:
                    raise ValueError("Unapproved PDF preview location.")
        validated.append(entry)
    validated.sort(key=lambda e:e["published_on"],reverse=True)
    return tuple(validated)


def find_publication(edition_key: str) -> dict | None:
    return next((e for e in publication_catalogue() if e["key"]==edition_key),None)


def edition_href(key: str,perspective: str="executive") -> str:
    return "?"+urlencode({"page":PUBLIC_ROUTE,"edition":key,"perspective":perspective})


def member_href(entry: dict,perspective: str="executive") -> str:
    return "?"+urlencode({
        "page":MEMBER_ROUTE,"view":"market-signals",
        "edition":entry["edition_slug"],"perspective":perspective,
    })


def _link(url: str,text: str,style="msl-action",event="") -> str:
    attr = ' data-hq-event="'+_h(event)+'"' if event else ""
    return '<a class="'+_h(style)+'" href="'+_h(url)+'" target="_self"'+attr+'>'+_h(text)+'</a>'


def _download_options(entry: dict, perspective: str, *, card=False) -> str:
    preview = preview_href(entry["key"], perspective)
    if not preview:
        return ""
    edition = perspective.title() + " Edition"
    full_style = "msl-action msl-action--ink" if card else "msl-action"
    return (
        f'<div class="msl-actions" role="group" aria-label="{edition} downloads">'
        f'<a class="msl-action msl-action--outline" href="{_h(preview)}" '
        f'target="_blank" rel="noopener" data-hq-event="market_signals_preview_{perspective}" '
        f'aria-label="Download free preview of the {edition} (PDF)">'
        'Download free preview <span aria-hidden="true">↓</span></a>'
        f'<a class="{full_style}" href="{_h(member_href(entry, perspective))}" target="_self" '
        f'data-hq-event="market_signals_edition_access_{perspective}" '
        f'aria-label="Get the full {edition} with a verified Advisory account">'
        'Get the full edition <span aria-hidden="true">→</span></a></div>'
        '<p class="msl-access-note">Download the 6-page preview without signing in. '
        'A free, verified Advisory account lets you read and download the full 13-page report.</p>'
    )


def _month(entry: dict) -> str:
    # The reviewed month can differ from the date the PDF was released.
    return entry["issue_label"].partition(" · ")[0]


def _issued(entry: dict, persona: str = "executive") -> str:
    value = entry["perspectives"][persona].get("published_on") or entry["published_on"]
    stamp = date.fromisoformat(value)
    return f'<time datetime="{stamp.isoformat()}">{stamp.day} {stamp:%B %Y}</time>'


def _image_url(entry: dict, persona: str, page: int) -> str:
    return f'app/static/market-signals/gallery/{entry["key"]}/{persona}-{page}.webp'


def _covers(entry: dict) -> str:
    covers = []
    for persona in ("executive", "jobseeker"):
        label = f'Explore the {_month(entry)} {persona.title()} Edition'
        covers.append(
            f'<a href="{_h(edition_href(entry["key"], persona))}" target="_self">'
            f'<img src="{_h(_image_url(entry, persona, 1))}" alt="{_h(label)}" '
            'width="1060" height="1500" decoding="async"></a>'
        )
    return '<div class="msl-covers">' + "".join(covers) + '</div>'


def _gallery(entry: dict, persona: str) -> str:
    reader = entry["perspectives"][persona]
    samples = reader.get("preview_files") or reader["sample_pages"]
    pages = [{"page": 1, "heading": "Cover"}, *sorted(samples, key=lambda x: x["page"])]
    issue = reader.get("published_on") or entry["published_on"]
    title = f'{persona.title()} Edition · {_month(entry)} · {issue}'
    links = []
    for item in pages:
        number = item["page"]
        label = "Cover" if number == 1 else f"Page {number}"
        description = f'{title} · {item["heading"]}'
        url = _h(_image_url(entry, persona, number))
        links.append(
            f'<a href="{url}" target="_blank" rel="noopener" title="{_h(description)}">'
            f'<img src="{url}" width="1060" height="1500" alt="{_h(description)}" '
            'loading="lazy" decoding="async">'
            f'{label} <span aria-hidden="true">↗</span></a>'
        )
    return f'<div class="msl-pages" role="group" aria-label="{_h(title)}">' + "".join(links) + '</div>'


def _release_index(entry: dict) -> str:
    reports = []
    for persona in entry["perspectives"]:
        overview = _link(edition_href(entry["key"], persona), persona.title()+" Edition →", "msl-more")
        reports.append(
            '<div class="msl-back-issue">' + overview + ' · ' + _issued(entry, persona)
            + _gallery(entry, persona) + '</div>'
        )
    overview_link = ""
    if entry["key"] == "2026-11-21":
        overview_link = _link(edition_href(entry["key"], "overview"),
                              "Full original release overview and video", "msl-more")
    return (
        '<article class="msl-release">'
        '<span class="msl-date">' + _issued(entry) + ' · ' + _h(entry["label"]) + '</span>'
        '<h3><a href="' + _h(edition_href(entry["key"])) + '" target="_self">'
        + _h(entry["title"]) + '</a></h3>'
        '<p>' + _h(entry["description"]) + '</p>'
        '<p class="msl-quiet">' + str(entry["observations"]) + ' approved observations · '
        + str(entry["evidence_series"]) + ' evidence series · '
        + (("Executive " + _h(entry["executive_version"]) + " and Jobseeker " + _h(entry["jobseeker_version"]))
           if entry.get("jobseeker_version") else "Initial executive-only research record") + '</p>'
        '<div class="msl-grid">' + "".join(reports) + '</div>' + overview_link + '</article>'
    )


def service_library_html() -> str:
    """Evergreen homepage; issue-specific facts belong to issue-specific URLs."""
    editions=publication_catalogue()
    latest=editions[0]
    executive=latest["perspectives"]["executive"]
    jobseeker=latest["perspectives"].get("jobseeker")
    if not jobseeker:
        raise ValueError("Latest release lacks the required two-audience publication.")
    month = _h(_month(latest))
    archive = "".join(_release_index(e) for e in editions[1:])
    dual_cards = ""
    for persona, reading in (("executive", executive), ("jobseeker", jobseeker)):
        downloads = _download_options(latest, persona, card=True)
        explore = _link(edition_href(latest["key"],persona), "Explore the "+persona.title()+" Edition",
                        "msl-more" if downloads else "msl-action msl-action--ink", "market_signals_library_"+persona)
        dual_cards += (
          '<article class="msl-audience">'
          '<span class="msl-eyebrow">'+persona.title()+' Edition · '+month+'</span>'
          '<h3>'+_h(reading["title"])+'</h3>'
          + _gallery(latest, persona) +
          '<p>'+_h(reading["lead"])+'</p>'
          + (explore+downloads if downloads else '<div class="msl-actions">'+explore+'</div>') +
          '</article>'
        )
    return (
      '<main class="site advisory-page ms-landing ms-library">'
      '<section class="msl-hero" aria-labelledby="market-research-library-title"><div class="container msl-front"><div>'
      '<span class="msl-new">New edition · '+month+'</span>'
      '<h1 id="market-research-library-title">Swedish AI &amp; Data Market Review</h1>'
      '<p>'+_h(latest["title"])+'</p>'
      '<p class="msl-muted">Read the Executive Edition if you’re hiring or the Jobseeker Edition if you’re looking for work in Sweden.</p>'
      '<div class="msl-actions">'+_link("#msl-current","Explore "+_month(latest))+
      _link("#msl-archive","Browse previous editions","msl-action msl-action--outline")+'</div>'
      '</div>'+_covers(latest)+'</div></section>'
      '<section class="msl-section msl-section--white" id="msl-current" aria-labelledby="msl-current-title"><div class="container">'
      '<span class="msl-date">Latest release · Published '+_issued(latest)+'</span>'
      '<h2 id="msl-current-title">'+month+' edition</h2>'
      '<p class="msl-intro">'+_h(latest["description"])+' Select any page to enlarge it.</p>'
      '<div class="msl-grid" style="margin-top:27px">'+dual_cards+'</div>'
      '<p class="msl-quiet">För dig som söker jobb inom AI och data i Sverige: du kan läsa utdraget utan konto. Hela rapporten är gratis med ett verifierat konto. '
      'Det är inte en lista över lediga jobb eller en prognos för dina personliga chanser att få anställning.</p>'
      '</div></section>'
      '<section class="msl-section msl-section--paper" id="msl-archive" aria-labelledby="msl-archive-title"><div class="container">'
      '<span class="msl-eyebrow">PUBLICATION ARCHIVE / VERIFIED RELEASE HISTORY</span>'
      '<h2 id="msl-archive-title">Previous editions</h2>'
      '<p class="msl-intro">Browse earlier reports by publication date. June–October records are retrospective advert samples, not full monthly reports.</p>'
      +archive+
      '<details><summary>Superseded technical revisions · 17 November 2026</summary>'
      '<p>Executive versions 2.0 and 2.0.1 were withdrawn in favour of the reviewed 2.0.2. '
      'Their original evidence is retained in the verified member archive.</p></details>'
      '</div></section>'
      '<section class="msl-section msl-section--white" aria-labelledby="msl-standard-title"><div class="container">'
      '<span class="msl-eyebrow">RESEARCH METHOD / READER TRUST</span>'
      '<h2 id="msl-standard-title">Independent analysis, with visible limitations.</h2>'
      '<div class="msl-grid">'
      '<div><h3>Evidence before conclusions.</h3><p class="msl-intro">We identify the publisher, the period, '
      'the population measured and the question each observation can actually answer. '
      'Vacancies, advertisements, survey intentions, AI adoption and consulting listings are not the same measure.</p></div>'
      '<div><h3>What the research can tell you.</h3><p class="msl-intro">Executive reports examine investment, '
      'staffing and capability choices. Jobseeker reports examine suitable roles, employer requirements and how to '
      'demonstrate relevant work. These reports do not list live vacancies, estimate salaries or predict individual outcomes.</p></div></div>'
      '<div class="msl-actions">'+_link("?page=advisory-market-demo","Explore the free historical research sample","msl-action msl-action--ink")+'</div>'
      '</div></section>'
      '<section class="msl-section msl-section--paper" aria-labelledby="msl-access-title"><div class="container">'
      '<div class="msl-final"><span class="msl-eyebrow">FREE READER ACCESS</span>'
      '<h3 id="msl-access-title">Read the complete report for your decision.</h3>'
      '<p>Register or sign in to Advisory to read the full approved editions, select historical research and '
      'download the full PDFs.</p>'
      '<div class="msl-actions">'+_link(member_href(latest,"executive"),"Read latest Executive Edition")+
      _link(member_href(latest,"jobseeker"),"Read latest Jobseeker Edition","msl-action msl-action--outline")+'</div>'
      '</div></div></section>'
      '</main>'
    )


def edition_landing_html(edition_key: str,perspective: str) -> str:
    """One stable public landing per dated release and genuinely published POV."""
    entry=find_publication(edition_key)
    if entry is None or perspective not in entry["perspectives"]:
        return (
           '<main class="site advisory-page ms-library"><section class="msl-hero">'
           '<div class="container"><p class="msl-eyebrow">MARKET SIGNALS / NOT AVAILABLE</p>'
           '<h1>This edition is not published.</h1><p>Choose an approved release from the research archive. '
           'Unreleased and withdrawn material is not offered as a current publication.</p>'
           '<div class="msl-actions">'+_link("?page=advisory-market-signals","Browse published research")+
           '</div></div></section></main>'
        )
    reader=entry["perspectives"][perspective]
    reader_issue=str(reader.get("published_on") or entry["published_on"])
    is_latest=publication_catalogue()[0]["key"]==edition_key
    historic=entry.get("jobseeker_version") is None
    subject=("Executive Edition "+entry["executive_version"] if perspective=="executive"
        else "Jobseeker Edition "+entry["jobseeker_version"])
    status="LATEST PUBLISHED EDITION" if is_latest else ("ORIGINAL ARCHIVE" if historic else "PREVIOUS PUBLISHED EDITION")
    other=("jobseeker" if perspective=="executive" else "executive")
    sibling=(
       '<a href="'+_h(edition_href(edition_key,other))+'" target="_self">'+
       _h("Explore the "+("Jobseeker" if other=="jobseeker" else "Executive")+" Edition from this release")+'</a>'
       if other in entry["perspectives"] else
       '<span>This initial archive preceded the standalone Jobseeker Edition.</span>'
    )
    focus=""
    for i,(headline,copy) in enumerate(reader["focus"],1):
        focus+=(
          '<article class="msl-focus"><span class="msl-number">'+f"{i:02d} / READER QUESTION"+'</span>'
          '<h3>'+_h(headline)+'</h3><p>'+_h(copy)+'</p></article>'
        )
    previews = _gallery(entry, perspective)
    member=member_href(entry,perspective)
    secondary=("Read this archived research" if historic else "Read full edition and download PDF")
    downloads = _download_options(entry, perspective)
    hero_actions = (downloads + _link("#msl-edition-contents","Explore this edition","msl-more") if downloads else
        '<div class="msl-actions">'+_link(member,secondary,"msl-action","market_signals_edition_access_"+perspective)+
        _link("#msl-edition-contents","Explore this edition","msl-action msl-action--outline")+'</div>')
    browse = "?page=advisory-market-signals#msl-archive"
    end_actions = (downloads + _link(browse,"Browse other releases","msl-more") if downloads else
        '<div class="msl-actions">'+_link(member,secondary)+
        _link(browse,"Browse other releases","msl-action msl-action--outline")+'</div>')
    limits=entry["limitations"]
    return (
      '<main class="site advisory-page ms-landing ms-library">'
      '<section class="msl-hero msl-hero--detail" aria-labelledby="msl-detail-title"><div class="container">'
      '<p class="msl-breadcrumb"><a href="?page=advisory-market-signals" target="_self">Market Signals / Release history</a>'
      ' / '+_h(entry["published_on"])+'</p>'
      '<span class="msl-eyebrow">'+_h(status)+' · '+_h(_month(entry))+' / '+_h(subject)+'</span>'
      '<h1 id="msl-detail-title">'+_h(reader["title"])+'</h1>'
      '<p>'+_h(reader["lead"])+'</p>'
      '<p class="msl-muted">'+_h(entry["issue_label"])+' · '+_h(subject)+
      ' issued '+_h(reader_issue)+' · '+_h(reader["audience"])+'</p>'
      +hero_actions+
      '</div></section>'
      '<section class="msl-section msl-section--white" aria-labelledby="msl-edition-brief-title"><div class="container">'
      '<span class="msl-eyebrow">READER EDITION / '+_h(reader_issue)+'</span>'
      '<h2 id="msl-edition-brief-title">Why this edition matters.</h2>'
      '<p class="msl-intro">'+_h(reader["value"])+'</p>'
      '<div class="msl-facts">'
      '<div class="msl-fact"><strong>'+str(entry["observations"])+'</strong><span>approved source observations in this dated release</span></div>'
      '<div class="msl-fact"><strong>'+str(entry["evidence_series"])+'</strong><span>source series with different populations and methods</span></div>'
      '<div class="msl-fact"><strong>'+str(entry["lens_count"])+'</strong><span>'+("archived interpretations" if historic else "distinct reader analyses")+'</span></div>'
      '</div><div class="msl-note"><strong>Research scope</strong> '+_h(entry["description"])+'</div>'
      '</div></section>'
      '<section class="msl-section msl-section--paper" id="msl-edition-contents" aria-labelledby="msl-edition-contents-title"><div class="container">'
      '<span class="msl-eyebrow">WHAT YOU WILL LEARN / '+_h(subject).upper()+'</span>'
      '<h2 id="msl-edition-contents-title">The questions this edition helps answer.</h2>'
      '<div class="msl-grid">'+focus+'</div>'
      '<div class="msl-note"><strong>What the complete edition includes:</strong> '+_h(reader["deliverable"])+'</div>'
      '</div></section>'
      + (('<section class="msl-section msl-section--white" aria-labelledby="msl-edition-preview-title"><div class="container">'
      '<span class="msl-eyebrow">INSIDE THE REPORT</span>'
      '<h2 id="msl-edition-preview-title">Inside the '+_h(_month(entry))+' '+perspective.title()+' Edition</h2>'
      '<p class="msl-intro">'+('Select a page to enlarge it. The free PDF also includes Jair Ribeiro’s signed summary and the sources.' if downloads else
        'These pages come from the dated edition shown above. The full report is available with a verified Advisory account.')+'</p>'
      +previews+'</div></section>') if previews else "")
      + '<section class="msl-section msl-section--white" aria-labelledby="msl-edition-access-title"><div class="container">'
      '<div class="msl-final">'
      '<span class="msl-eyebrow">ORIGINAL RESEARCH / PROTECTED FULL ACCESS</span>'
      '<h3 id="msl-edition-access-title">Read the research in its original context.</h3>'
      '<p>'+_h(limits)+'</p>'
      + ('<p>Sign in or create a free Advisory account to open this release in the member archive.</p>' if not downloads else "")
      + end_actions +
      '</div>'
      '<div class="msl-note"><strong>Other reading perspective:</strong> '+sibling+'</div>'
      '<p class="msl-quiet">För dig som söker jobb inom AI och data i Sverige: hela rapporten är på engelska och gratis med ett verifierat konto. '
      'Den är inte en lista över aktuella jobb eller en prognos för din anställning.</p>'
      '</div></section></main>'
    )

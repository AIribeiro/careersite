"""Featured Home writing and compact editorial continuation panels.

The Home spotlight rotates a relevance-ranked shortlist across all four Thinking formats.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from html import escape
from secrets import choice
from random import SystemRandom
from datetime import datetime, timezone
from math import log1p
import json
from urllib.parse import urlsplit


@dataclass(frozen=True)
class HomeArticlePreview:
    slug: str
    title: str
    deck: str
    kind_topic: str
    published_label: str
    read_minutes: int
    href: str
    image_url: str
    image_alt: str
    content_type: str = "article"
    score: float = 1.0
    access_label: str = ""
    details: str = ""


def _eligible_home_writing(published: tuple) -> tuple:
    """Only current, published Thinking articles and Executive AI Briefings."""
    from thinking_weekly_brief import is_weekly_brief

    return tuple(
        article for article in published
        if article.status == "published"
        and article.slug.strip()
        and article.title.strip()
        and not is_weekly_brief(article)
    )


def top_read_home_pool(published: tuple, counts: dict[str, int], *, limit: int = 10) -> tuple:
    """Rank by genuine unique-session readership, then choose only from Top N.

    Publication recency and slug make equal-read ties deterministic. The pool
    may be smaller than ten when fewer eligible records exist. Never use
    unpublished items or Weekly AI issues to fill it.
    """
    eligible = _eligible_home_writing(published)
    if not eligible or limit < 1:
        return ()
    # Stable-sort the date tie-breaker before sorting by verified read counts.
    ordered = sorted(
        eligible,
        key=lambda item: (item.published_at or item.updated_at or "", item.slug),
        reverse=True,
    )
    ordered.sort(key=lambda item: max(0, counts.get(item.slug, 0)), reverse=True)
    return tuple(ordered[:limit])


def _cms_home_preview(article) -> HomeArticlePreview:
    """Convert a published CMS record into a safe, linked Home preview."""
    from site_cms import article_relative_url, cms_feature_image_url

    is_briefing = article.kind.strip().casefold() == "executive briefing"
    return HomeArticlePreview(
        slug=article.slug,
        title=article.title,
        deck=article.subtitle.strip() or article.excerpt.strip(),
        kind_topic=article.kind_topic,
        published_label=article.published_label,
        read_minutes=article.read_minutes,
        href=article_relative_url(article),
        image_url=cms_feature_image_url(article),
        image_alt=article.header_image_alt or article.title,
        content_type="briefing" if is_briefing else "article",
    )


def current_home_popular_article() -> HomeArticlePreview:
    """Select afresh from the live Top 10; reuse cached metadata/read counts.

    CMS and read-count queries are cached for 180 seconds by the shared
    portfolio layer. Only the *candidate pool* is stable during that window;
    the displayed story is selected anew on every Home render.
    """
    from site_cms import fetch_published_articles, fetch_public_article_reads

    try:
        published = fetch_published_articles()
        reads = fetch_public_article_reads()
        ranked = top_read_home_pool(published, reads)
        if ranked:
            return _cms_home_preview(choice(ranked))
    except (RuntimeError, ValueError, TimeoutError, TypeError):
        # The homepage must remain functional during analytics/CMS outages.
        # Avoid presenting a stale static preview as an independently
        # verified readership ranking.
        pass

    # Only used if current readership or catalogue data cannot be retrieved.
    # This does not claim to be a popularity-ranked selection.
    return current_snapshot_writing()


def current_home_article(*, exclude_slug: str = "") -> HomeArticlePreview:
    """Select one published Thinking article or Executive AI Briefing per render.

    CMS publication status is authoritative. The legacy Thinking catalog remains
    an editorial fallback during a CMS outage, and it rotates independently too.
    """
    from site_cms import fetch_published_articles

    try:
        published = fetch_published_articles()
    except (RuntimeError, ValueError, TimeoutError):
        published = ()

    eligible = _eligible_home_writing(published)
    if eligible:
        # Footer recommendations stay independent of the Home Top 10.
        alternatives = tuple(item for item in eligible if item.slug != exclude_slug)
        return _cms_home_preview(choice(alternatives if alternatives else eligible))

    from thinking_articles import article_relative_url as legacy_relative_url
    from thinking_articles import article_social_image_url, published_articles

    legacy_pool = tuple(published_articles())
    alternatives = tuple(item for item in legacy_pool if item.slug != exclude_slug)
    legacy = choice(alternatives if alternatives else legacy_pool)
    return HomeArticlePreview(
        slug=legacy.slug,
        title=legacy.title,
        deck=legacy.standfirst,
        kind_topic=legacy.kind_topic,
        published_label=legacy.published_label,
        read_minutes=legacy.read_minutes,
        href=legacy_relative_url(legacy),
        image_url=article_social_image_url(legacy),
        image_alt=f"Article cover: {legacy.title}",
    )


def current_governance_writing(*, exclude_slug: str = "") -> HomeArticlePreview:
    """Instant, governance-relevant reading without a synchronous CMS fetch.

    The shortlist consists only of previously verified published records and
    includes both Thinking articles and Executive AI Briefings. Selection still
    rotates on each page render. All other pages retain the live CMS catalogue.
    """
    from governance_writing_snapshot import GOVERNANCE_WRITING

    alternatives = tuple(item for item in GOVERNANCE_WRITING if item[1] != exclude_slug)
    title, slug, deck, kind, category, minutes, published = choice(
        alternatives if alternatives else GOVERNANCE_WRITING
    )
    is_briefing = kind == "Executive Briefing"
    return HomeArticlePreview(
        slug=slug,
        title=title,
        deck=deck,
        kind_topic=f"{kind} · {category}",
        published_label=published,
        read_minutes=minutes,
        href=f"?page={'briefing' if is_briefing else 'thinking'}&article={slug}",
        image_url="",
        image_alt=title,
        content_type="briefing" if is_briefing else "article",
    )


def current_snapshot_writing(*, exclude_slug: str = "") -> HomeArticlePreview:
    """Random current published article/briefing metadata without a network call.

    The full libraries and article pages stay live; this preview-only snapshot
    keeps non-editorial navigation responsive during backend cache misses.
    """
    from site_writing_snapshot import PUBLIC_WRITING_SNAPSHOT

    alternative = tuple(row for row in PUBLIC_WRITING_SNAPSHOT if row["slug"] != exclude_slug)
    selected = choice(alternative if alternative else PUBLIC_WRITING_SNAPSHOT)
    is_briefing = selected["kind"].strip().casefold() == "executive briefing"
    return HomeArticlePreview(
        slug=selected["slug"],
        title=selected["title"],
        deck=selected["deck"],
        kind_topic=f'{selected["kind"]} · {selected["category"]}',
        published_label=selected["published_label"],
        read_minutes=selected["read_minutes"],
        href=f'?page={"briefing" if is_briefing else "thinking"}&article={selected["slug"]}',
        image_url="",
        image_alt=selected["title"],
        content_type="briefing" if is_briefing else "article",
    )



def _spotlight_kind(article) -> str:
    from article_access import is_editorial_article
    from thinking_weekly_brief import is_weekly_brief
    if is_weekly_brief(article):
        return "weekly_ai"
    if article.kind.strip().casefold() == "executive briefing":
        return "briefing"
    return "article" if is_editorial_article(article) else ""


def spotlight_shortlist(published, reads, *, now=None) -> tuple[HomeArticlePreview, ...]:
    """Rank inside each format, never compare incomparable readership totals.

    Freshness (45%), verified session readership (35%, log scaled),
    editorial featured flag (10%) and immediate full access (10%).
    Reserve a place for the newest release in every format. Weekly AI
    is time-sensitive: use only its three newest distinct weekly editions.
    Handbooks have no comparable per-volume view counts; rotate all published
    volumes equally rather than inventing readership or publication dates.
    """
    from article_access import article_is_locked, first_published_at
    from briefing_reader_access import briefing_is_locked
    from thinking_weekly_brief import sorted_editions
    from weekly_ai_reader_access import weekly_ai_is_premium
    from thinking_handbooks import VOLUMES, SERIES_EDITION

    now = now or datetime.now(timezone.utc)
    eligible = [
        item for item in published
        if item.status == "published" and item.slug.strip() and item.title.strip()
        and (item.subtitle.strip() or item.excerpt.strip())
        and first_published_at(item) is not None and first_published_at(item) <= now
        and _spotlight_kind(item)
    ]
    weekly = sorted_editions(eligible)[:3]
    pool = []
    for kind, limit, half_life in (("article", 6, 40), ("briefing", 6, 40), ("weekly_ai", 3, 10)):
        items = weekly if kind == "weekly_ai" else [
            item for item in eligible if _spotlight_kind(item) == kind
        ]
        if not items:
            continue
        newest = max(items, key=lambda a: (first_published_at(a), a.slug))
        read_max = max((max(0, reads.get(a.slug, 0)) for a in items), default=0) if reads is not None else 0
        scored = []
        for item in items:
            age = max(0, (now - first_published_at(item)).total_seconds() / 86400)
            freshness = 0.5 ** (age / half_life)
            readership = log1p(max(0, reads.get(item.slug, 0))) / log1p(read_max) if read_max else freshness
            locked = (
                briefing_is_locked(item, now=now) if kind == "briefing"
                else weekly_ai_is_premium(item, published=published, now=now) if kind == "weekly_ai"
                else article_is_locked(item, published=published, now=now)
            )
            score = .45 * freshness + .35 * readership + .10 * bool(item.featured) + .10 * (not locked)
            scored.append((item, round(max(.05, score), 4), locked))
        scored.sort(key=lambda pair: (pair[1], first_published_at(pair[0]), pair[0].slug), reverse=True)
        selected = scored[:limit]
        if all(item.slug != newest.slug for item, _, _ in selected):
            selected[-1] = next(pair for pair in scored if pair[0].slug == newest.slug)
        for item, score, locked in selected:
            preview = _cms_home_preview(item)
            pool.append(replace(
                preview, content_type=kind, score=score,
                access_label="Free preview" if locked else "Open access",
                kind_topic=("Weekly AI · Friday perspective" if kind == "weekly_ai" else preview.kind_topic),
            ))
    for number, title, cover, anchor, description, pages in VOLUMES:
        edition = SERIES_EDITION
        pool.append(HomeArticlePreview(
            slug=f"handbook-{anchor}", title=title, deck=description,
            kind_topic="Executive Handbook · The State of AI in Sweden",
            published_label=f"Volume {number} · {edition}", read_minutes=0,
            href=f"?page=handbooks#handbook-{anchor}", image_url=f"app/static/{cover}",
            image_alt=f"{title} executive handbook cover", content_type="handbook",
            score=.8, access_label="Free preview", details=f"{pages} pages",
        ))
    return tuple(pool)


def home_spotlight_pool() -> tuple[HomeArticlePreview, ...]:
    """Use cached public CMS metadata. A reader-count failure only changes ranking."""
    from site_cms import fetch_published_articles, fetch_public_article_reads
    try:
        published = fetch_published_articles()
    except (RuntimeError, ValueError, TimeoutError, TypeError):
        published = ()
    reads = None
    if published:
        try:
            reads = fetch_public_article_reads()
        except (RuntimeError, ValueError, TimeoutError, TypeError):
            pass
    pool = spotlight_shortlist(published, reads)
    if published:
        return pool
    # Verified preview-only snapshot is a fallback, not a readership ranking.
    from site_writing_snapshot import PUBLIC_WRITING_SNAPSHOT
    fallback = []
    for kind in ("article", "briefing"):
        rows = [r for r in PUBLIC_WRITING_SNAPSHOT
                if (r["kind"].strip().casefold() == "executive briefing") == (kind == "briefing")]
        for row in rows[:6]:
            fallback.append(HomeArticlePreview(
                slug=row["slug"], title=row["title"], deck=row["deck"],
                kind_topic=f'{row["kind"]} · {row["category"]}',
                published_label=row["published_label"], read_minutes=row["read_minutes"],
                href=f'?page={"briefing" if kind == "briefing" else "thinking"}&article={row["slug"]}',
                image_url="", image_alt=row["title"], content_type=kind, score=.5,
            ))
    return tuple(fallback) + pool


def _spotlight_payload(article: HomeArticlePreview) -> dict:
    item = asdict(article)
    image = article.image_url
    # Streamlit does not serve every custom media endpoint. Keep verified static
    # and externally hosted images; use an intentional editorial fallback otherwise.
    if image.startswith("app/static/"):
        pass
    elif (urlsplit(image).scheme != "https"
          or "/cms-header/" in image or "/cms-social/" in image
          or "/social/" in image or "/weekly-ai-cover/" in image):
        image = ""
    item["image_url"] = image
    item["meta"] = " · ".join(filter(None, (
        article.published_label, article.details or
        (f"{article.read_minutes} min read" if article.read_minutes else ""), article.access_label,
    )))
    item["action"] = {
        "article": "Read the article", "briefing": "Read the briefing",
        "weekly_ai": "Read Weekly AI", "handbook": "Explore the handbook",
    }.get(article.content_type, "Explore")
    if article.access_label == "Free preview" and article.content_type != "handbook":
        item["action"] = "Read the preview"
    item["art_label"] = {
        "article": "AI · Data · Leadership", "briefing": "Executive AI Briefing",
        "weekly_ai": "Weekly AI", "handbook": "The State of AI in Sweden",
    }.get(article.content_type, "Thinking")
    return item


HOME_EDITORIAL_CSS = """<style>
.site .home-featured-topline .home-spotlight-actions{display:flex;flex-wrap:wrap;align-items:center;gap:12px 18px}
.site button.home-spotlight-next{background:transparent;border:0;border-bottom:1px solid rgba(154,96,58,.5);padding:4px 0;color:var(--ink);font:750 12px/1.5 Arial,sans-serif;cursor:pointer}
.site button.home-spotlight-next[hidden]{display:none}
.site button.home-spotlight-next:focus-visible{outline:2px solid var(--copper);outline-offset:4px}
.site .home-featured-story[data-spotlight-type="handbook"] .home-featured-media img{width:auto;height:calc(100% - 34px);max-width:70%;max-height:270px;box-shadow:-3px 3px #eee9df,-5px 5px #86968d,4px 12px 20px #0006;transform:rotate(2deg)}
@media(max-width:700px){.site .home-featured-story[data-spotlight-type="handbook"] .home-featured-media img{height:calc(100% - 20px);max-height:175px}.site .home-featured-story[data-spotlight-no-art="true"] a.home-featured-media{height:100px;max-height:100px}.site .home-featured-topline .home-spotlight-actions{margin-top:8px}}
/* Keep all editorial collections within one compact Home section. */
.site .home-featured-topline a.home-featured-archive{
  color:var(--ink)!important;text-decoration:none!important;
  font:750 12px/1.5 Arial,sans-serif;border-bottom:1px solid rgba(154,96,58,.5);
  padding-bottom:4px;white-space:nowrap
}
.site .home-featured-topline a.home-featured-archive:hover{color:var(--copper)!important;border-bottom-color:var(--copper)}
.site .home-editorial-options{
  display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;
  margin-top:17px;border-bottom:1px solid #d9d2ca
}
.site a.home-editorial-option{
  display:flex;min-width:0;flex-direction:column;gap:8px;
  padding:20px 22px 21px;color:var(--ink)!important;
  text-decoration:none!important
}
.site a.home-editorial-option:first-child{padding-left:0}
.site a.home-editorial-option + a.home-editorial-option{border-left:1px solid #d9d2ca}
.site a.home-editorial-option:last-child{padding-right:0}
.site .home-editorial-option-label{
  color:#986344;font:800 10px/1.5 Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase
}
.site .home-editorial-option-title{
  color:#1a2d40;font:500 clamp(19px,2vw,23px)/1.2 Georgia,serif
}
.site .home-editorial-option-summary{
  color:#5b6671;font:400 13px/1.55 Arial,sans-serif;max-width:43ch
}
.site .home-editorial-option-action{
  margin-top:auto;padding-top:4px;color:#8f5836;font:750 12px/1.5 Arial,sans-serif
}
.site a.home-editorial-option:hover .home-editorial-option-action{text-decoration:underline;text-underline-offset:4px}
.site .home-reader-invitation{
  display:flex;justify-content:space-between;align-items:center;gap:20px;
  padding:21px 0 0
}
.site .home-reader-invitation-copy{min-width:0;max-width:700px}
.site .home-reader-invitation-label{
  display:block;color:#8d6045;font:800 10px/1.5 Arial,sans-serif;
  letter-spacing:.12em;text-transform:uppercase;margin-bottom:5px
}
.site .home-reader-invitation p{margin:0;color:#596570;font:400 13px/1.6 Arial,sans-serif}
.site a.home-reader-invitation-link{
  flex:0 0 auto;color:var(--ink)!important;text-decoration:none!important;
  font:750 12px/1.5 Arial,sans-serif;border-bottom:1px solid rgba(154,96,58,.6);
  padding:8px 0;white-space:nowrap
}
.site a.home-reader-invitation-link:hover{color:var(--copper)!important;border-bottom-color:var(--copper)}
.site .home-featured-archive:focus-visible,.site .home-editorial-option:focus-visible,
.site .home-reader-invitation-link:focus-visible{outline:3px solid var(--copper);outline-offset:4px}
@media(max-width:760px){
  .site .home-editorial-options{grid-template-columns:minmax(0,1fr)}
  .site a.home-editorial-option{padding:19px 0}
  .site a.home-editorial-option + a.home-editorial-option{border-left:0;border-top:1px solid #d9d2ca;padding:19px 0}
  .site .home-reader-invitation{align-items:flex-start;flex-direction:column;gap:8px}
  .site a.home-reader-invitation-link{align-self:flex-start}
}
</style>"""

def home_featured_article(*, instant: bool = False) -> str:
    """Render one immediate preview and a lightweight client rotation shortlist."""
    from handbook_release import handbooks_available, RELEASE_LABEL
    reader_copy = (
        "Immediate access to new articles, executive briefings, Weekly AI, complete Executive Handbooks and available infographics."
        if handbooks_available() else
        f"Immediate access to new articles, executive briefings, Weekly AI and available infographics. Complete Executive Handbooks launch on {RELEASE_LABEL}."
    )
    pool = home_spotlight_pool() if instant else ()
    if pool:
        first_kind = choice(tuple(sorted({item.content_type for item in pool})))
        group = [item for item in pool if item.content_type == first_kind]
        article = SystemRandom().choices(group, weights=[item.score for item in group], k=1)[0]
    else:
        article = current_home_article()
    data = _spotlight_payload(article)
    payload = escape(json.dumps([_spotlight_payload(item) for item in pool],
                                ensure_ascii=False, separators=(",", ":")), quote=True)
    title = escape(article.title)
    deck = escape(article.deck)
    kind = escape(article.kind_topic)
    meta = escape(data["meta"])
    href = escape(article.href, quote=True)
    image_source = data["image_url"]
    image_url = escape(image_source, quote=True)
    image_alt = escape(article.image_alt, quote=True)
    content_type = escape(article.content_type, quote=True)
    read_label = escape(data["action"])
    aria_label = escape(f"Explore {article.title}", quote=True)
    slug = escape(article.slug, quote=True)
    event_prefix = f'handbooks_home_spotlight_{slug}' if article.content_type == 'handbook' else 'home_featured_article'
    image = (
        f'<img src="{image_url}" alt="{image_alt}" loading="lazy" decoding="async">'
        if image_source else
        f'<span class="home-featured-art-fallback" aria-hidden="true">{escape(data["art_label"])}</span>'
    )
    return (
        HOME_EDITORIAL_CSS
        + f'<section class="section home-featured" data-analytics-section="home-featured-article" data-home-spotlight-pool="{payload}">'
        '<div class="container">'
        '<div class="home-featured-topline">'
        '<p class="eyebrow">From my writing</p>'
        '<div class="home-spotlight-actions"><a class="home-featured-archive" href="?page=thinking" target="_self" '
        'data-hq-event="home_writing_thinking">Explore Thinking <span aria-hidden="true">→</span></a>'
        '<button type="button" class="home-spotlight-next" hidden>Another pick ↻</button></div>'
        '</div>'
        f'<article class="home-featured-story" data-spotlight-type="{content_type}" data-spotlight-no-art="{str(not image_source).lower()}">'
        f'<a class="home-featured-media" href="{href}" target="_self" '
        f'data-hq-event="{event_prefix}_image" data-hq-content-slug="{slug}" '
        f'data-hq-content-type="{content_type}" '
        f'aria-label="{aria_label}">{image}</a>'
        '<div class="home-featured-copy">'
        f'<p class="home-featured-kind">{kind}</p>'
        f'<h2><a href="{href}" target="_self" data-hq-event="{event_prefix}_title" '
        f'data-hq-content-slug="{slug}" data-hq-content-type="{content_type}">{title}</a></h2>'
        f'<p class="home-featured-deck">{deck}</p>'
        f'<p class="home-featured-date">{meta}</p>'
        f'<a class="home-featured-read" href="{href}" target="_self" '
        f'data-hq-event="{event_prefix}_open" data-hq-content-type="{content_type}" '
        f'data-hq-content-slug="{slug}">{read_label} <span aria-hidden="true">→</span></a>'
        '</div></article>'
        '<div class="home-editorial-options" aria-label="Explore the editorial collections">'
        '<a class="home-editorial-option" href="?page=thinking#weekly-ai" target="_self" '
        'data-analytics-section="home-weekly-ai-promo" data-hq-event="home_weekly_ai_open">'
        '<span class="home-editorial-option-label">Weekly AI · Every Friday</span>'
        '<span class="home-editorial-option-title">The AI week, through a leadership lens.</span>'
        '<span class="home-editorial-option-summary">A one-minute read or listen on what changed and what deserves attention.</span>'
        '<span class="home-editorial-option-action">Read Weekly AI <span aria-hidden="true">→</span></span>'
        '</a>'
        '<a class="home-editorial-option" href="?page=briefings" target="_self" '
        'data-analytics-section="home-executive-briefings" data-hq-event="briefings_home_open">'
        '<span class="home-editorial-option-label">Executive AI Briefings</span>'
        '<span class="home-editorial-option-title">The decisions behind the technology.</span>'
        '<span class="home-editorial-option-summary">Operating perspectives on ownership, risk, investment and business value.</span>'
        '<span class="home-editorial-option-action">Explore briefings <span aria-hidden="true">→</span></span>'
        '</a>'
        '<a class="home-editorial-option" href="?page=handbooks" target="_self" '
        'data-analytics-section="home-executive-handbooks" data-hq-event="home_handbooks_open">'
        '<span class="home-editorial-option-label">Executive Handbooks</span>'
        '<span class="home-editorial-option-title">The State of AI in Sweden.</span>'
        '<span class="home-editorial-option-summary">Annual sector research on AI adoption, business value and leadership choices.</span>'
        '<span class="home-editorial-option-action">Explore handbooks <span aria-hidden="true">→</span></span>'
        '</a>'
        '</div>'
        '<aside class="home-reader-invitation" data-analytics-section="home-premium-library" '
        'aria-label="Reader Library">'
        '<div class="home-reader-invitation-copy">'
        '<span class="home-reader-invitation-label">Reader Library</span>'
        f'<p>{reader_copy} Register for free or sign in.</p>'
        '</div>'
        '<a class="home-reader-invitation-link" href="?page=readers" target="_self" '
        'data-hq-event="home_premium_library_open">Open the reader library <span aria-hidden="true">→</span></a>'
        '</aside>'
        '</div></section>'
    )



def home_weekly_ai_strip() -> str:
    """Compact, image-free discovery point. Thinking stays the canonical parent page.

    Always lead to the latest issue within Thinking, rather than linking to a
    static slug that will become stale at the next Friday publication.
    """
    return '''<style>
.home-weekly-bridge{background:#f8f5ef;padding:8px 0 22px}
.home-weekly-bridge-inner{display:grid;grid-template-columns:104px minmax(0,1fr) auto;align-items:center;gap:25px;background:#fff;border:1px solid #d8d2c9;border-left:4px solid #bb8460;padding:22px 28px;box-shadow:0 9px 23px rgba(13,29,48,.055)}
.home-weekly-mark{display:flex;flex-direction:column;gap:0;padding-right:22px;border-right:1px solid #dfd9d2;color:#17304a;font:850 13px/1.1 Arial,sans-serif;letter-spacing:.14em}
.home-weekly-mark strong{font:500 48px/.94 Georgia,serif;letter-spacing:-.06em;color:#b57951}
.home-weekly-copy{min-width:0}
.home-weekly-copy small{display:block;margin-bottom:6px;color:#9a633c;font:800 10px/1.3 Arial,sans-serif;letter-spacing:.09em;text-transform:uppercase}
.home-weekly-copy h2{font:500 clamp(22px,2.3vw,30px)/1.16 Georgia,serif;letter-spacing:-.025em;color:#192d42;margin:0 0 5px}
.home-weekly-copy p{margin:0;color:#596570;font:400 13px/1.5 Arial,sans-serif}
.home-weekly-open{display:inline-flex;white-space:nowrap;align-items:center;justify-content:center;min-height:44px;box-sizing:border-box;padding:12px 18px;color:#fff!important;background:#1a334b;text-decoration:none!important;font:750 12px/1.4 Arial,sans-serif;transition:background .15s}
.home-weekly-open:hover,.home-weekly-open:focus-visible{background:#315573}
@media(max-width:850px){.home-weekly-bridge-inner{grid-template-columns:90px minmax(0,1fr);gap:18px;padding:21px}.home-weekly-mark{padding-right:15px}.home-weekly-open{grid-column:2;justify-self:start}}
@media(max-width:560px){.home-weekly-bridge-inner{grid-template-columns:1fr;gap:12px;padding:20px}.home-weekly-mark{flex-direction:row;align-items:baseline;gap:7px;border-right:0;border-bottom:1px solid #dfd9d2;padding:0 0 12px}.home-weekly-mark strong{font-size:33px}.home-weekly-open{grid-column:1;width:100%}}
@media(prefers-reduced-motion:reduce){.home-weekly-open{transition:none}}
</style>
<section class="home-weekly-bridge" data-analytics-section="home-weekly-ai-promo" aria-label="Weekly AI leadership perspective">
<div class="container"><div class="home-weekly-bridge-inner">
<div class="home-weekly-mark" aria-hidden="true"><span>WEEKLY</span><strong>AI</strong></div>
<div class="home-weekly-copy"><small>Every Friday · One-minute read or listen</small><h2>The AI week, through a leadership lens.</h2><p>What changed, why it matters to the enterprise, and what leaders should examine next.</p></div>
<a class="home-weekly-open" href="?page=thinking#weekly-ai" target="_self" data-hq-event="home_weekly_ai_open">Read this week’s perspective →</a>
</div></div></section>'''


def compact_writing_footer(*, exclude_slug: str = "", local_fast: bool = False, fast_public: bool = False) -> str:
    """A restrained editorial continuation for public pages.

    The small cover is CSS-only on purpose: CMS cover images are much too large
    and may be unavailable in cross-page footers. A deterministic typographic
    cover prevents broken assets, full-size images and layout shifts.
    """
    article = (
        current_governance_writing(exclude_slug=exclude_slug) if local_fast
        else current_snapshot_writing(exclude_slug=exclude_slug) if fast_public
        else current_home_article(exclude_slug=exclude_slug)
    )
    is_briefing = article.content_type == "briefing"
    href = escape(article.href, quote=True)
    slug = escape(article.slug, quote=True)
    title = escape(article.title)
    deck = escape(article.deck)
    published = escape(article.published_label)
    kind = "Executive AI Briefing" if is_briefing else "Thinking article"
    cover_label = "BRIEFING" if is_briefing else "THINKING"
    content_type = "briefing" if is_briefing else "article"
    read_label = "Read briefing" if is_briefing else "Read article"
    readable_title = escape(article.title, quote=True)

    return (
        '<section class="writing-footer" data-analytics-section="site-writing-footer" '
        'aria-label="From my writing">'
        '<div class="container writing-footer-inner">'
        f'<a class="writing-footer-art" href="{href}" target="_self" '
        f'data-hq-event="writing_footer_image" data-hq-content-slug="{slug}" '
        f'data-hq-content-type="{content_type}" '
        f'aria-label="Read {readable_title}">'
        '<span class="writing-footer-art-rule" aria-hidden="true"></span>'
        '<span class="writing-footer-art-mark" aria-hidden="true">AI</span>'
        f'<span class="writing-footer-art-label" aria-hidden="true">{cover_label}</span>'
        '</a>'
        '<div class="writing-footer-copy">'
        '<div class="writing-footer-overline"><span>From my writing</span>'
        f'<span class="writing-footer-separator" aria-hidden="true">/</span><span>{kind}</span></div>'
        f'<h2><a href="{href}" target="_self" title="{readable_title}" '
        f'data-hq-event="writing_footer_title" data-hq-content-slug="{slug}" '
        f'data-hq-content-type="{content_type}">{title}</a></h2>'
        f'<p class="writing-footer-deck">{deck}</p>'
        f'<span class="writing-footer-meta">{published} · {article.read_minutes} min read</span>'
        '</div>'
        '<div class="writing-footer-action">'
        f'<a class="writing-footer-open" href="{href}" target="_self" '
        f'data-hq-event="writing_footer_open" '
        f'data-hq-content-slug="{slug}" data-hq-content-type="{content_type}">'
        f'{read_label} <span aria-hidden="true">↗</span></a>'
        '<nav aria-label="Writing collections">'
        '<a href="?page=thinking" target="_self" data-hq-event="writing_footer_thinking">Thinking</a>'
        '<a href="?page=thinking#weekly-ai" target="_self" data-hq-event="writing_footer_weekly_ai">Weekly AI</a>'
        '<a href="?page=briefings" target="_self" data-hq-event="writing_footer_briefings">Briefings</a>'
        '</nav></div></div></section>'
    )


def inject_writing_footer(document: str, page: str, *, article_slug: str = "") -> str:
    """Attach the compact feature once, within main and above the site footer.

    Executive Briefings retain the decision-contact block as their final
    editorial section, so insert the writing strip just before that block.
    """
    # About has its own intentional three-way navigation after the personal story.
    # Avoid competing with it via the generic random editorial strip.
    # Core portfolio pages have their own tailored closing navigation.
    # Article reader pages (including ?page=thinking&article=...) retain
    # the editorial "From my writing" feature, not the catalogue navigation.
    has_closing_navigation = (
        page in {"home", "about", "impact", "ai-data-governance", "contact", "welcome", "analytics", "admin", "advisory-market-demo", "advisory-market-signals"}
        or (page == "thinking" and not article_slug)
    )
    if has_closing_navigation or 'data-analytics-section="site-writing-footer"' in document:
        return document
    if "<main" not in document or "</main>" not in document:
        return document

    feature = compact_writing_footer(
        exclude_slug=article_slug,
        local_fast=(page == "ai-data-governance"),
        fast_public=(page not in {"home", "ai-data-governance"}),
    )
    briefing_contact = '<section class="briefings-conversation"'
    if briefing_contact in document:
        return document.replace(briefing_contact, feature + briefing_contact, 1)

    index = document.rfind("</main>")
    return document[:index] + feature + document[index:]

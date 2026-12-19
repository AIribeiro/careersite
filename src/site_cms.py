from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone, timedelta
from html import escape
from io import BytesIO
from functools import lru_cache
import base64
import hashlib
import json
import math
from pathlib import Path
import re
import time
import unicodedata
from urllib import error, parse, request
from uuid import uuid4

import bleach
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

from site_analytics import ANALYTICS_PUBLISHABLE_KEY, ANALYTICS_URL
from site_cms_links import refresh_article_html
from briefing_content_policy import validate_briefing_employer_anonymity
from premium_article_editorial import (
    needs_first_publication_review, premium_article_issues,
)

OWNER_EMAIL = "jair.ribeiro@outlook.it"
TABLE = "careersite_articles"
IMAGE_BUCKET = "careersite-article-images"
BASE_URL = "https://jairribeiro.com"
MEDIA_ORIGIN = "https://jairribeiro-ai.streamlit.app"  # Static assets, not premium page links.
DEFAULT_SOCIAL_IMAGE = f"{MEDIA_ORIGIN}/app/static/jair-ribeiro-social-preview.png"

ALLOWED_TAGS = [
    "p", "br", "h2", "h3", "h4", "strong", "b", "em", "i", "u", "s",
    "blockquote", "ul", "ol", "li", "a", "hr", "code", "pre", "div", "span",
    "figure", "figcaption", "img",
]
ALLOWED_ATTRIBUTES = {
    "a": ["href", "title", "target", "rel", "data-hq-event", "download"],
    "img": ["src", "alt", "width", "height", "loading", "decoding"],
    "figure": ["class", "data-analytics-section"],
    "figcaption": ["class"],
    "div": ["class"],
    "span": ["class"],
}

DOMAIN_PHRASES = (
    "enterprise ai", "ai strategy", "ai governance", "responsible ai", "ai adoption",
    "operating model", "ai operating model", "data governance", "data readiness",
    "business value", "ai value", "ai roi", "ai portfolio", "portfolio management",
    "agentic ai", "generative ai", "genai", "artificial intelligence", "data analytics",
    "data and analytics", "change management", "human accountability", "ai coe",
    "center of excellence", "centre of excellence", "scale readiness", "ai scale",
)

STOPWORDS = {
    "about", "after", "again", "against", "also", "among", "another", "because", "before",
    "being", "between", "both", "business", "could", "does", "doing", "during", "each",
    "from", "have", "having", "into", "itself", "more", "most", "other", "over", "same",
    "should", "some", "such", "than", "that", "their", "there", "these", "they", "this",
    "through", "under", "very", "what", "when", "where", "which", "while", "with", "would",
    "your", "ours", "ourselves", "the", "and", "for", "are", "but", "not", "you", "all",
    "can", "has", "had", "was", "were", "will", "its", "our", "how", "why", "who",
}

CATEGORY_RULES = (
    ("AI Governance", ("governance", "responsible ai", "accountability", "risk", "control")),
    ("AI Adoption", ("adoption", "change management", "workflow", "literacy", "capability")),
    ("Portfolio & Value", ("portfolio", "roi", "value", "investment", "use case", "use-case")),
    ("AI Operating Model", ("operating model", "coe", "center of excellence", "centre of excellence", "ownership")),
    ("Data & Analytics", ("data governance", "data readiness", "analytics", "data quality", "data ownership")),
    ("Enterprise AI", ("enterprise ai", "scale", "strategy", "agentic", "generative ai", "genai")),
)


@dataclass
class CmsArticle:
    id: str | None = None
    title: str = ""
    slug: str = ""
    subtitle: str = ""
    content_html: str = ""
    aside_html: str = ""
    excerpt: str = ""
    header_image_url: str = ""
    header_image_alt: str = ""
    seo_title: str = ""
    meta_description: str = ""
    keywords: tuple[str, ...] = ()
    hashtags: tuple[str, ...] = ()
    category: str = ""
    kind: str = "Article"
    source_url: str = ""
    status: str = "draft"
    featured: bool = False
    legacy_key: str = ""
    read_minutes: int = 1
    social_title: str = ""
    social_description: str = ""
    author_name: str = "Jair Ribeiro"
    show_tags_publicly: bool = False
    published_at: str = ""
    created_at: str = ""
    updated_at: str = ""

    @classmethod
    def from_row(cls, row: dict) -> "CmsArticle":
        def text(name: str) -> str:
            value = row.get(name)
            return "" if value is None else str(value)

        return cls(
            id=text("id") or None,
            title=text("title"),
            slug=text("slug"),
            subtitle=text("subtitle"),
            content_html=text("content_html"),
            aside_html=text("aside_html"),
            excerpt=text("excerpt"),
            header_image_url=text("header_image_url"),
            header_image_alt=text("header_image_alt"),
            seo_title=text("seo_title"),
            meta_description=text("meta_description"),
            keywords=tuple(row.get("keywords") or ()),
            hashtags=tuple(row.get("hashtags") or ()),
            category=text("category"),
            kind=text("kind") or "Article",
            source_url=text("source_url"),
            status=text("status") or "draft",
            featured=bool(row.get("featured", False)),
            legacy_key=text("legacy_key"),
            read_minutes=max(1, int(row.get("read_minutes") or 1)),
            social_title=text("social_title"),
            social_description=text("social_description"),
            author_name=text("author_name") or "Jair Ribeiro",
            show_tags_publicly=bool(row.get("show_tags_publicly", False)),
            published_at=text("published_at"),
            created_at=text("created_at"),
            updated_at=text("updated_at"),
        )

    @property
    def topic(self) -> str:
        return self.category or "Enterprise AI"

    @property
    def tags(self) -> tuple[str, ...]:
        return self.keywords

    @property
    def published_iso(self) -> str:
        value = self.published_at or self.updated_at or self.created_at
        return value[:10] if value else datetime.now(timezone.utc).date().isoformat()

    @property
    def published_label(self) -> str:
        return format_date(self.published_at or self.updated_at or self.created_at)

    @property
    def kind_topic(self) -> str:
        return f"{self.kind} · {self.topic}"

    @property
    def read_label(self) -> str:
        label = self.published_label or "Draft"
        return f"{label} · {self.read_minutes} min read"


def sanitize_article_html(value: str) -> str:
    cleaned = bleach.clean(
        value or "",
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        protocols=["http", "https", "mailto"],
        strip=True,
    )
    cleaned = re.sub(r'<a\s+([^>]*href="https?://[^>]+)>', _safe_external_link, cleaned, flags=re.I)
    return cleaned.strip()


def _safe_external_link(match: re.Match[str]) -> str:
    attrs = match.group(1)
    if "target=" not in attrs.lower():
        attrs += ' target="_blank"'
    if "rel=" not in attrs.lower():
        attrs += ' rel="noopener noreferrer"'
    return f"<a {attrs}>"


def strip_html(value: str) -> str:
    text = re.sub(r"<[^>]+>", " ", value or "")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value or "").encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", normalized.lower()).strip("-")
    return slug[:150] or f"article-{int(time.time())}"


def _trim_sentence(value: str, limit: int) -> str:
    value = re.sub(r"\s+", " ", value or "").strip()
    if len(value) <= limit:
        return value
    shortened = value[: max(0, limit - 1)].rstrip()
    cut = max(shortened.rfind(". "), shortened.rfind("; "), shortened.rfind(", "))
    if cut >= int(limit * 0.6):
        shortened = shortened[: cut + 1]
    else:
        space = shortened.rfind(" ")
        if space > 0:
            shortened = shortened[:space]
    return shortened.rstrip(" ,;:-") + "…"


def _seo_title(title: str) -> str:
    base = re.sub(r"\s+", " ", title).strip()
    suffix = " | Jair Ribeiro"
    if len(base) + len(suffix) <= 60:
        return base + suffix
    return _trim_sentence(base, 59)


def _keyword_candidates(title: str, body: str) -> list[str]:
    corpus = f"{title} {body}".lower()
    candidates: list[str] = []
    for phrase in DOMAIN_PHRASES:
        if phrase in corpus:
            candidates.append(phrase.title().replace("Ai", "AI").replace("Roi", "ROI").replace("Coe", "CoE"))

    words = re.findall(r"\b[a-zA-Z][a-zA-Z-]{3,}\b", f"{title} {body}")
    counts: dict[str, int] = {}
    display: dict[str, str] = {}
    for word in words:
        key = word.lower().strip("-")
        if key in STOPWORDS or len(key) < 4:
            continue
        counts[key] = counts.get(key, 0) + 1
        display.setdefault(key, word)
    for key, _count in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
        candidate = display[key].strip("-.,:;")
        if candidate and candidate.lower() not in {x.lower() for x in candidates}:
            candidates.append(candidate)
        if len(candidates) >= 10:
            break
    return candidates[:10]


def _category(title: str, body: str) -> str:
    corpus = f"{title} {body}".lower()
    best = (0, "Enterprise AI")
    for category, terms in CATEGORY_RULES:
        score = sum(corpus.count(term) for term in terms)
        if score > best[0]:
            best = (score, category)
    return best[1]


def _hashtag(value: str) -> str:
    special = {
        "enterprise ai": "#EnterpriseAI", "ai strategy": "#AIStrategy", "ai governance": "#AIGovernance",
        "responsible ai": "#ResponsibleAI", "ai adoption": "#AIAdoption", "ai roi": "#AIROI",
        "ai value": "#AIValue", "ai portfolio": "#AIPortfolio", "ai operating model": "#AIOperatingModel",
        "operating model": "#OperatingModel", "data governance": "#DataGovernance",
        "data readiness": "#DataReadiness", "agentic ai": "#AgenticAI", "generative ai": "#GenerativeAI",
        "genai": "#GenAI", "ai coe": "#AICoE", "business value": "#BusinessValue",
    }
    key = value.lower().strip()
    if key in special:
        return special[key]
    parts = re.findall(r"[A-Za-z0-9]+", value)
    return "#" + "".join(part[:1].upper() + part[1:] for part in parts)[:48]


def generate_metadata(title: str, content_html: str, subtitle: str = "", has_image: bool = False) -> dict[str, object]:
    body = strip_html(content_html)
    source = subtitle.strip() or body
    excerpt = _trim_sentence(body or subtitle, 280)
    meta = _trim_sentence(source, 158)
    keywords = _keyword_candidates(title, body)
    category = _category(title, body)
    seed = [category] + keywords
    hashtags: list[str] = []
    for item in seed:
        tag = _hashtag(item)
        if tag != "#" and tag.lower() not in {x.lower() for x in hashtags}:
            hashtags.append(tag)
        if len(hashtags) >= 8:
            break
    words = re.findall(r"\b\w+\b", body)
    return {
        "slug": slugify(title),
        "seo_title": _seo_title(title),
        "meta_description": meta,
        "excerpt": excerpt,
        "keywords": keywords[:10],
        "hashtags": hashtags[:8],
        "category": category,
        "social_title": _trim_sentence(title, 100),
        "social_description": _trim_sentence(subtitle.strip() or excerpt, 180),
        "header_image_alt": f'Header image for “{title.strip()}” by Jair Ribeiro' if has_image and title.strip() else "",
        "read_minutes": max(1, min(120, math.ceil(max(1, len(words)) / 220))),
    }


def format_date(value: str | None) -> str:
    if not value:
        return ""
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return dt.strftime("%-d %b %Y")
    except (ValueError, TypeError):
        return str(value)[:10]


def _request_json(
    method: str,
    url: str,
    *,
    token: str | None = None,
    payload: object | None = None,
    prefer: str | None = None,
    timeout: int = 15,
) -> object:
    body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {"apikey": ANALYTICS_PUBLISHABLE_KEY, "Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if prefer:
        headers["Prefer"] = prefer
    req = request.Request(url, data=body, method=method, headers=headers)
    try:
        with request.urlopen(req, timeout=timeout) as response:
            raw = response.read()
            if not raw:
                return None
            return json.loads(raw.decode("utf-8"))
    except error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(detail)
            message = parsed.get("msg") or parsed.get("message") or parsed.get("error_description") or detail
        except json.JSONDecodeError:
            message = detail
        raise RuntimeError(f"Supabase request failed ({exc.code}): {str(message)[:300]}") from exc
    except error.URLError as exc:
        raise RuntimeError("Supabase is temporarily unreachable.") from exc


def _rest_url(query: str) -> str:
    return f"{ANALYTICS_URL.rstrip('/')}/rest/v1/{query}"


def owner_signup(password: str) -> dict:
    if len(password) < 12:
        raise ValueError("Use a password with at least 12 characters.")
    result = _request_json(
        "POST",
        f"{ANALYTICS_URL.rstrip('/')}/auth/v1/signup",
        payload={"email": OWNER_EMAIL, "password": password},
    )
    return result if isinstance(result, dict) else {}


def owner_signin(password: str) -> dict:
    result = _request_json(
        "POST",
        f"{ANALYTICS_URL.rstrip('/')}/auth/v1/token?grant_type=password",
        payload={"email": OWNER_EMAIL, "password": password},
    )
    if not isinstance(result, dict) or not result.get("access_token"):
        raise RuntimeError("Sign-in did not return an authenticated session.")
    user = result.get("user") or {}
    email_value = str(user.get("email") or "").lower()
    if email_value != OWNER_EMAIL:
        raise RuntimeError("This account is not authorized for the portfolio CMS.")
    return result


def owner_refresh(refresh_token: str) -> dict:
    result = _request_json(
        "POST",
        f"{ANALYTICS_URL.rstrip('/')}/auth/v1/token?grant_type=refresh_token",
        payload={"refresh_token": refresh_token},
    )
    if not isinstance(result, dict) or not result.get("access_token"):
        raise RuntimeError("Could not refresh the owner session.")
    return result


def ensure_owner_session(session: dict | None) -> dict | None:
    if not session:
        return None
    expires_at = int(session.get("expires_at") or 0)
    if expires_at and expires_at - int(time.time()) > 90:
        return session
    refresh_token = str(session.get("refresh_token") or "")
    if not refresh_token:
        return None
    try:
        return owner_refresh(refresh_token)
    except RuntimeError:
        return None


@st.cache_data(ttl=180, show_spinner=False)
def fetch_published_articles() -> tuple[CmsArticle, ...]:
    """Public catalogue metadata, not entire article bodies on every cache miss.

    Individual article readers still use fetch_public_article for full HTML.
    Authenticated CMS workspaces retain full-fidelity editing endpoints.
    """
    fields = (
        "id", "title", "slug", "subtitle", "excerpt", "header_image_url",
        "header_image_alt", "seo_title", "meta_description", "keywords",
        "hashtags", "category", "kind", "source_url", "status", "featured",
        "legacy_key", "read_minutes", "social_title", "social_description",
        "author_name", "show_tags_publicly", "published_at", "created_at",
        "updated_at",
    )
    query = (
        f"{TABLE}?select={','.join(fields)}&status=eq.published&"
        "order=featured.desc,published_at.desc.nullslast,updated_at.desc"
    )
    result = _request_json("GET", _rest_url(query), timeout=5)
    rows = result if isinstance(result, list) else []
    return tuple(CmsArticle.from_row(row) for row in rows)


@st.cache_data(ttl=60, show_spinner=False)
def fetch_public_article(slug: str) -> CmsArticle | None:
    safe_slug = parse.quote(slugify(slug), safe="")
    query = f"{TABLE}?select=*&slug=eq.{safe_slug}&status=eq.published&limit=1"
    result = _request_json("GET", _rest_url(query), timeout=5)
    if isinstance(result, list) and result:
        return CmsArticle.from_row(result[0])
    return None


@st.cache_data(ttl=180, show_spinner=False)
def fetch_public_article_reads() -> dict[str, int]:
    """Published-article visits, deduplicated per article/browser session.

    The read-only RPC returns counts only, never analytics event rows or visitor
    identifiers. Refresh after 60 seconds, rather than on every page render.
    """
    result = _request_json("GET", _rest_url("rpc/careersite_public_article_reads"), timeout=5)
    if not isinstance(result, list):
        raise RuntimeError("Article readership is temporarily unavailable.")
    counts: dict[str, int] = {}
    for row in result:
        if not isinstance(row, dict) or not isinstance(row.get("slug"), str):
            raise RuntimeError("Article readership returned an unexpected response.")
        try:
            count = int(row["reads"])
        except (KeyError, TypeError, ValueError) as exc:
            raise RuntimeError("Article readership returned invalid counts.") from exc
        if count < 0:
            raise RuntimeError("Article readership returned invalid counts.")
        counts[row["slug"]] = count
    return counts


def _public_reads_or_none() -> dict[str, int] | None:
    """Distinguish a temporarily unavailable count from a genuine zero."""
    try:
        return fetch_public_article_reads()
    except (RuntimeError, ValueError):
        return None


def article_read_count_label(slug: str, counts: dict[str, int] | None) -> str:
    if counts is None:
        return "reads unavailable"
    count = max(0, int(counts.get(slug, 0)))
    return f"{count:,} {'read' if count == 1 else 'reads'}"


def article_read_metadata(article: CmsArticle, counts: dict[str, int] | None) -> str:
    """HTML-safe metadata: publication date · reading time · article visits."""
    return f"{escape(article.read_label)} · {article_read_count_label(article.slug, counts)}"


def admin_list_articles(access_token: str) -> list[CmsArticle]:
    query = f"{TABLE}?select=*&order=updated_at.desc"
    result = _request_json("GET", _rest_url(query), token=access_token)
    rows = result if isinstance(result, list) else []
    return [CmsArticle.from_row(row) for row in rows]


def _article_payload(article: CmsArticle) -> dict[str, object]:
    content_html = sanitize_article_html(article.content_html)
    if not article.legacy_key:
        content_html = refresh_article_html(content_html)

    return {
        "title": article.title.strip(),
        "slug": slugify(article.slug or article.title),
        "subtitle": article.subtitle.strip() or None,
        "content_html": content_html,
        "aside_html": sanitize_article_html(article.aside_html),
        "excerpt": article.excerpt.strip(),
        "header_image_url": article.header_image_url.strip() or None,
        "header_image_alt": article.header_image_alt.strip() or None,
        "seo_title": article.seo_title.strip() or None,
        "meta_description": article.meta_description.strip() or None,
        "keywords": list(article.keywords),
        "hashtags": [tag if str(tag).startswith("#") else f"#{tag}" for tag in article.hashtags],
        "category": article.category.strip() or None,
        "kind": article.kind.strip() or "Article",
        "source_url": article.source_url.strip() or None,
        "status": article.status if article.status in {"draft", "published"} else "draft",
        "legacy_key": article.legacy_key.strip() or None,
        "read_minutes": max(1, min(120, int(article.read_minutes or 1))),
        "social_title": article.social_title.strip() or None,
        "social_description": article.social_description.strip() or None,
        "author_name": "Jair Ribeiro",
        "show_tags_publicly": bool(article.show_tags_publicly),
        "published_at": article.published_at or None,
    }



PREMIUM_BRIEFING_CUTOFF = "2026-11-06"


def premium_artwork_required(article: CmsArticle) -> bool:
    """Do not silently force old, known-working Briefings through a new file path."""
    return (
        article.kind.strip().casefold() == "executive briefing"
        and bool(article.created_at)
        and article.created_at[:10] >= PREMIUM_BRIEFING_CUTOFF
    )


def premium_artwork_ready(article: CmsArticle) -> bool:
    """Prepublication check for the shared first-party bundle; no browser claim."""
    if not premium_artwork_required(article):
        return True
    from briefing_approved_asset_renderer import (
        ArtworkError, load_bundle, validate_bundle
    )
    from briefing_infographic_engine import source_fingerprint
    try:
        manifest = load_bundle(
            article.slug, expected_fingerprint=source_fingerprint(article)
        )
        if manifest is None or manifest["article_fingerprint"] != source_fingerprint(article):
            return False
        validate_bundle(manifest)
        return True
    except (ArtworkError, ValueError, OSError):
        return False


def assert_premium_artwork_ready(article: CmsArticle) -> None:
    if not premium_artwork_ready(article):
        raise ValueError(
            "Publish blocked: this new Executive Briefing needs an approved, "
            "source-fingerprint-matched premium desktop/mobile artwork and A4 PDF "
            "bundle. See docs/executive_briefings_premium_visual_release.md."
        )


def save_article(access_token: str, article: CmsArticle) -> CmsArticle:
    validate_briefing_employer_anonymity(article)
    if not article.title.strip():
        raise ValueError("Title is required.")
    if not strip_html(article.content_html):
        raise ValueError("Article body is required.")
    if article.status == "published" and needs_first_publication_review(article):
        issues = premium_article_issues(article)
        if issues:
            raise ValueError(
                "Premium Article publication blocked. Complete the public executive "
                "introduction before publishing: " + " ".join(issues)
            )
    payload = _article_payload(article)
    if article.kind.strip().casefold() == "executive briefing" and article.status == "published":
        from briefing_infographic_store import has_approved_visual
        if not article.id or not has_approved_visual(article, access_token):
            raise ValueError(
                "Publish blocked: approve an infographic that matches the saved "
                "Executive Briefing content before publication."
            )
    if article.kind.strip().casefold() == "executive briefing" and article.status == "published":
        assert_premium_artwork_ready(article)
    if article.id:
        result = _request_json(
            "PATCH",
            _rest_url(f"{TABLE}?id=eq.{parse.quote(article.id, safe='')}"),
            token=access_token,
            payload=payload,
            prefer="return=representation",
        )
    else:
        result = _request_json(
            "POST",
            _rest_url(TABLE),
            token=access_token,
            payload=payload,
            prefer="return=representation",
        )
    rows = result if isinstance(result, list) else []
    if not rows:
        raise RuntimeError("The article save returned no row.")
    # The database publication trigger selects the highlight. Do not override it
    # with an editor checkbox or clear another article's featured flag here.
    saved = CmsArticle.from_row(rows[0])
    fetch_published_articles.clear()
    fetch_public_article.clear()
    return saved


def delete_article(access_token: str, article_id: str) -> None:
    _request_json(
        "DELETE",
        _rest_url(f"{TABLE}?id=eq.{parse.quote(article_id, safe='')}"),
        token=access_token,
        prefer="return=minimal",
    )
    fetch_published_articles.clear()
    fetch_public_article.clear()


def change_article_status(access_token: str, article_id: str, status: str) -> CmsArticle:
    if status not in {"draft", "published"}:
        raise ValueError("Unsupported article status.")
    if status == "published":
        # Validate the persisted record immediately before publication. A
        # status-only update must not bypass the save-time editorial guard.
        current = _request_json(
            "GET",
            _rest_url(f"{TABLE}?select=*&id=eq.{parse.quote(article_id, safe='')}&limit=1"),
            token=access_token,
        )
        if not isinstance(current, list) or not current:
            raise RuntimeError("Briefing publication check could not read the article.")
        saved_for_review = CmsArticle.from_row(current[0])
        validate_briefing_employer_anonymity(saved_for_review)
        if needs_first_publication_review(saved_for_review):
            issues = premium_article_issues(saved_for_review)
            if issues:
                raise ValueError(
                    "Premium Article publication blocked. Open the Content Studio "
                    "editor and complete the public executive introduction: "
                    + " ".join(issues)
                )
        if saved_for_review.kind.strip().casefold() == "executive briefing":
            from briefing_infographic_store import has_approved_visual
            if not has_approved_visual(saved_for_review, access_token):
                raise ValueError("Approve a current infographic before publishing this briefing.")
            assert_premium_artwork_ready(saved_for_review)
    result = _request_json(
        "PATCH",
        _rest_url(f"{TABLE}?id=eq.{parse.quote(article_id, safe='')}"),
        token=access_token,
        payload={"status": status},
        prefer="return=representation",
    )
    rows = result if isinstance(result, list) else []
    if not rows:
        raise RuntimeError("The article status update returned no row.")
    fetch_published_articles.clear()
    fetch_public_article.clear()
    return CmsArticle.from_row(rows[0])


def update_article_header_image(
    access_token: str,
    article_id: str,
    header_image_url: str,
    header_image_alt: str = "",
) -> CmsArticle:
    """Persist only the image fields so replacing art does not save unrelated editor changes."""
    payload = {"header_image_url": header_image_url}
    if header_image_alt:
        payload["header_image_alt"] = header_image_alt
    result = _request_json(
        "PATCH",
        _rest_url(f"{TABLE}?id=eq.{parse.quote(article_id, safe='')}"),
        token=access_token,
        payload=payload,
        prefer="return=representation",
    )
    rows = result if isinstance(result, list) else []
    if not rows:
        raise RuntimeError("The header image update returned no row.")
    fetch_published_articles.clear()
    fetch_public_article.clear()
    return CmsArticle.from_row(rows[0])


def duplicate_article(access_token: str, article: CmsArticle) -> CmsArticle:
    copy_article = CmsArticle(**asdict(article))
    copy_article.id = None
    copy_article.title = f"Copy of {article.title}"
    copy_article.slug = f"{slugify(article.slug or article.title)}-copy-{int(time.time())}"
    copy_article.status = "draft"
    copy_article.featured = False
    copy_article.legacy_key = ""
    copy_article.published_at = ""
    copy_article.created_at = ""
    copy_article.updated_at = ""
    return save_article(access_token, copy_article)


HEADER_IMAGE_SIZE = (1600, 800)


def normalize_header_image(data: bytes, mime_type: str) -> bytes:
    """Normalize CMS header art to a safe 2:1 canvas without cropping source content."""
    if not data:
        raise ValueError("Header image is empty.")
    try:
        with Image.open(BytesIO(data)) as source:
            image = ImageOps.exif_transpose(source).convert("RGB")
    except Exception as exc:
        raise ValueError("Header image could not be decoded.") from exc

    target_w, target_h = HEADER_IMAGE_SIZE
    target_ratio = target_w / target_h
    source_ratio = image.width / max(image.height, 1)

    if image.size == HEADER_IMAGE_SIZE and mime_type == "image/webp":
        return data

    if abs(source_ratio - target_ratio) < 0.01:
        canvas = image.resize(HEADER_IMAGE_SIZE, Image.Resampling.LANCZOS)
    else:
        background = ImageOps.fit(
            image,
            HEADER_IMAGE_SIZE,
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.5),
        ).filter(ImageFilter.GaussianBlur(radius=28))
        foreground = ImageOps.contain(
            image,
            HEADER_IMAGE_SIZE,
            method=Image.Resampling.LANCZOS,
        )
        x = (target_w - foreground.width) // 2
        y = (target_h - foreground.height) // 2
        background.paste(foreground, (x, y))
        canvas = background

    output = BytesIO()
    canvas.save(output, format="WEBP", quality=92, method=6)
    return output.getvalue()


def upload_header_image(access_token: str, slug: str, filename: str, mime_type: str, data: bytes) -> str:
    if mime_type not in {"image/jpeg", "image/png", "image/webp", "image/avif"}:
        raise ValueError("Header image must be JPEG, PNG, WebP or AVIF.")
    if len(data) > 5 * 1024 * 1024:
        raise ValueError("Header image must be 5 MB or smaller.")

    normalized = normalize_header_image(data, mime_type)
    if len(normalized) > 5 * 1024 * 1024:
        raise ValueError("Normalized header image must be 5 MB or smaller.")

    path = f"{slugify(slug)}/{int(time.time())}-{uuid4().hex[:10]}.webp"
    url = f"{ANALYTICS_URL.rstrip('/')}/storage/v1/object/{IMAGE_BUCKET}/{parse.quote(path, safe='/')}"
    headers = {
        "apikey": ANALYTICS_PUBLISHABLE_KEY,
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "image/webp",
    }
    req = request.Request(url, data=normalized, method="POST", headers=headers)
    try:
        with request.urlopen(req, timeout=30):
            pass
    except error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Image upload failed ({exc.code}): {detail[:240]}") from exc
    return f"{ANALYTICS_URL.rstrip('/')}/storage/v1/object/public/{IMAGE_BUCKET}/{parse.quote(path, safe='/')}"
def delete_header_image(access_token: str, image_url: str) -> None:
    marker = f"/storage/v1/object/public/{IMAGE_BUCKET}/"
    if marker not in image_url:
        return
    path = parse.unquote(image_url.split(marker, 1)[1])
    url = f"{ANALYTICS_URL.rstrip('/')}/storage/v1/object/{IMAGE_BUCKET}/{parse.quote(path, safe='/')}"
    headers = {
        "apikey": ANALYTICS_PUBLISHABLE_KEY,
        "Authorization": f"Bearer {access_token}",
    }
    req = request.Request(url, method="DELETE", headers=headers)
    try:
        with request.urlopen(req, timeout=20):
            pass
    except error.HTTPError:
        return


COMPETITIVE_ADVANTAGE_HEADER_SLUG = "when-everyone-has-ai-what-still-creates-competitive-advantage"
COMPETITIVE_ADVANTAGE_HEADER_REVISION = "2026-10-02-2"


def _header_font(size: int, *, bold: bool = False, serif: bool = False, italic: bool = False):
    candidates: list[Path] = []
    if serif:
        if italic:
            candidates.append(Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"))
        if bold:
            candidates.append(Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"))
        candidates.append(Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"))
    else:
        if bold:
            candidates.append(Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
        candidates.append(Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
    for path in candidates:
        if path.exists():
            try:
                return ImageFont.truetype(str(path), size=size)
            except OSError:
                continue
    return ImageFont.load_default()


@lru_cache(maxsize=1)
def _render_competitive_advantage_header() -> bytes | None:
    """Render the branded header from Jair's portfolio photo.

    This avoids depending on an external image URL for the featured article and
    guarantees that the article card and article page use the intended visual.
    """
    source_path = (
        Path(__file__).resolve().parents[1]
        / "images"
        / "92A1E13A-B3D2-4153-92B4-836861F9995C.jpg"
    )
    if not source_path.exists():
        return None

    width, height = 1760, 880
    try:
        with Image.open(source_path) as source:
            source = source.convert("RGB")

            background = ImageOps.fit(
                source,
                (width, height),
                method=Image.Resampling.LANCZOS,
                centering=(0.5, 0.42),
            ).filter(ImageFilter.GaussianBlur(12))
            canvas = background.convert("RGBA")

            # Cool the background and keep the left half quiet enough for copy.
            blue_tint = Image.new("RGBA", (width, height), (4, 20, 38, 96))
            canvas = Image.alpha_composite(canvas, blue_tint)

            portrait = ImageOps.fit(
                source,
                (900, height),
                method=Image.Resampling.LANCZOS,
                centering=(0.5, 0.38),
            ).convert("RGBA")
            portrait_mask = Image.new("L", portrait.size, 255)
            mask_draw = ImageDraw.Draw(portrait_mask)
            for x in range(220):
                mask_draw.line((x, 0, x, height), fill=int(255 * (x / 220)))
            portrait.putalpha(portrait_mask)
            canvas.alpha_composite(portrait, (860, 0))

        overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        for x in range(width):
            if x < 1040:
                alpha = int(242 - (x / 1040) * 125)
            else:
                alpha = 95
            overlay_draw.line((x, 0, x, height), fill=(4, 15, 29, max(70, alpha)))
        canvas = Image.alpha_composite(canvas, overlay)

        draw = ImageDraw.Draw(canvas)
        white = (248, 249, 252, 255)
        muted = (205, 216, 228, 255)
        cyan = (49, 211, 236, 255)
        line = (49, 211, 236, 150)

        label_font = _header_font(22, bold=True)
        title_font = _header_font(68, bold=True, serif=True)
        body_font = _header_font(28)
        signature_font = _header_font(34, serif=True, italic=True)

        draw.text((84, 76), "PEOPLE  ·  DATA  ·  AI  ·  REAL IMPACT", font=label_font, fill=muted)
        draw.line((84, 142, 250, 142), fill=cyan, width=4)

        title_lines = [
            ("When Everyone", white),
            ("Has AI, What Still", white),
            ("Creates Competitive", cyan),
            ("Advantage?", cyan),
        ]
        y = 184
        for line_text, color in title_lines:
            draw.text((84, y), line_text, font=title_font, fill=color)
            y += 78

        subtitle = (
            "As AI becomes easier to access, the real difference comes from how "
            "companies connect it to business priorities, workflows, people and measurable results."
        )
        words = subtitle.split()
        lines: list[str] = []
        current = ""
        max_width = 760
        for word in words:
            candidate = f"{current} {word}".strip()
            if current and draw.textbbox((0, 0), candidate, font=body_font)[2] > max_width:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
        y = 545
        for text_line in lines[:4]:
            draw.text((84, y), text_line, font=body_font, fill=muted)
            y += 42

        # Subtle network cues around the portrait to preserve the AI/business visual language.
        nodes = [(1160, 132), (1485, 216), (1545, 430), (1415, 645)]
        for idx, (nx, ny) in enumerate(nodes):
            draw.ellipse((nx - 34, ny - 34, nx + 34, ny + 34), outline=line, width=2)
            if idx:
                px, py = nodes[idx - 1]
                draw.line((px + 34, py, nx - 34, ny), fill=line, width=2)

        draw.text((1390, 785), "Jair Ribeiro", font=signature_font, fill=white)
        draw.line((1510, 830, 1660, 830), fill=cyan, width=3)

        output = BytesIO()
        canvas.convert("RGB").save(output, format="WEBP", quality=90, method=6)
        return output.getvalue()
    except (OSError, ValueError):
        return None


def bundled_header_parts(slug: str) -> tuple[Path, ...]:
    directory = (
        Path(__file__).resolve().parents[1]
        / "assets"
        / "cms_headers"
        / slugify(slug)
    )
    if not directory.is_dir():
        return ()
    return tuple(sorted(directory.glob("part_*.b64")))


@lru_cache(maxsize=64)
def bundled_header_bytes(slug: str) -> bytes | None:
    normalized_slug = slugify(slug)
    if normalized_slug == COMPETITIVE_ADVANTAGE_HEADER_SLUG:
        rendered = _render_competitive_advantage_header()
        if rendered is not None:
            return rendered

    parts = bundled_header_parts(normalized_slug)
    if not parts:
        return None
    try:
        data = b"".join(
            base64.b64decode(part.read_text(encoding="utf-8").strip(), validate=True)
            for part in parts
        )
    except (OSError, ValueError):
        return None
    if len(data) < 12 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        return None
    return data


@lru_cache(maxsize=64)
def _briefing_cover_asset(slug: str) -> tuple[bytes, str] | None:
    """Read verified source-controlled briefing covers; no remote reader image fetch."""
    clean = slugify(slug)
    root = Path(__file__).resolve().parents[1] / "static" / "briefing-artwork" / clean
    manifest_path = root / "manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        spec = manifest.get("cover") or {}
        if manifest.get("slug") != clean or spec.get("file") != "cover.webp":
            return None
        binary_path = root / "cover.webp"
        if not (1000 < binary_path.stat().st_size < 1500000):
            return None
        content = binary_path.read_bytes()
        if content[:4] != b"RIFF" or content[8:12] != b"WEBP":
            return None
        if hashlib.sha256(content).hexdigest() != spec.get("sha256"):
            return None
        with Image.open(BytesIO(content)) as source:
            if source.format != "WEBP" or source.size != (spec.get("width"), spec.get("height")):
                return None
            source.verify()
        return content, str(manifest.get("article_fingerprint") or "")
    except (OSError, ValueError, KeyError, TypeError):
        return None


def effective_header_image_url(article: CmsArticle) -> str:
    """Return only a URL; catalogue rendering never generates or embeds art."""
    if article.header_image_url:
        return article.header_image_url
    # Friday covers are generated after CMS publication. Derive the canonical
    # image from the edition slug so a null header_image_url never hides it
    # from the reader, featured previews or social/crawler metadata.
    from thinking_weekly_brief import is_weekly_brief, weekly_edition_cover_url
    if is_weekly_brief(article):
        return weekly_edition_cover_url(article.slug)
    if article.kind.strip().casefold() == "executive briefing":
        cover = _briefing_cover_asset(article.slug)
        if cover:
            version = hashlib.sha256(cover[0]).hexdigest()[:12]
            return (
                "https://raw.githubusercontent.com/AIribeiro/careersite/main/"
                f"static/briefing-artwork/{slugify(article.slug)}/cover.webp?v={version}"
            )
    normalized = slugify(article.slug)
    if normalized == COMPETITIVE_ADVANTAGE_HEADER_SLUG:
        source = (
            Path(__file__).resolve().parents[1] / "images"
            / "92A1E13A-B3D2-4153-92B4-836861F9995C.jpg"
        )
        if source.is_file():
            version = parse.quote(COMPETITIVE_ADVANTAGE_HEADER_REVISION, safe="")
            return f"{MEDIA_ORIGIN}/cms-header/{normalized}.webp?v={version}"
        return ""

    parts = bundled_header_parts(normalized)
    if not parts:
        return ""
    try:
        # Version lookup uses only file metadata, not decoded image bytes.
        version_input = "|".join(f"{part.name}:{part.stat().st_size}" for part in parts)
    except OSError:
        return ""
    version = hashlib.sha256(version_input.encode("utf-8")).hexdigest()[:12]
    return f"{MEDIA_ORIGIN}/cms-header/{normalized}.webp?v={version}"


def embedded_header_image_src(article: CmsArticle) -> str:
    """The editorial image is a cacheable URL except for explicit draft previews.

    Keep manually uploaded URLs (and draft data URIs) authoritative.
    Repository-backed headers are delivered via /cms-header, not HTML base64.
    """
    return effective_header_image_url(article)


def reader_header_image_src(article: CmsArticle) -> str:
    """Render one repository-backed editorial image on its reader page.

    The bundled header remains visible even when public custom media routes are
    unavailable on Cloud. Only the single article reader embeds the image;
    catalogue pages never inflate their HTML with multiple base64 covers.
    """
    from sweden_article_media import SLUG as SWEDEN_ARTICLE_SLUG, image_src as sweden_image_src
    if article.slug == SWEDEN_ARTICLE_SLUG:
        return sweden_image_src("header.webp")
    if article.header_image_url:
        return article.header_image_url
    from thinking_weekly_brief import is_weekly_brief, weekly_edition_cover_url
    if is_weekly_brief(article):
        return weekly_edition_cover_url(article.slug)
    if article.kind.strip().casefold() == "executive briefing":
        cover = _briefing_cover_asset(article.slug)
        if cover:
            from briefing_infographic_engine import source_fingerprint
            if cover[1] == source_fingerprint(article):
                return "data:image/webp;base64," + base64.b64encode(cover[0]).decode("ascii")
    image = bundled_header_bytes(article.slug)
    if image:
        return "data:image/webp;base64," + base64.b64encode(image).decode("ascii")
    return ""


def article_relative_url(article: CmsArticle) -> str:
    page = "briefing" if article.kind.strip().casefold() == "executive briefing" else "thinking"
    return f"?page={page}&article={parse.quote(article.slug, safe='')}"


def article_url(article: CmsArticle) -> str:
    page = "briefing" if article.kind.strip().casefold() == "executive briefing" else "thinking"
    return f"{BASE_URL}/{page}/{parse.quote(article.slug, safe='')}"


def article_preview_url(article: CmsArticle) -> str:
    return f"{article_url(article)}?source=application&role=Test"


CMS_SOCIAL_SIZE = (1200, 627)


def cms_social_image_url(article: CmsArticle) -> str:
    payload = "|".join(
        [
            article.slug,
            article.social_title or article.title,
            article.social_description or article.meta_description or article.excerpt,
            article.updated_at or article.published_at or article.published_iso,
        ]
    )
    version = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:12]
    return f"{MEDIA_ORIGIN}/cms-social/{parse.quote(slugify(article.slug), safe='')}.png?v={version}"


def cms_feature_image_url(article: CmsArticle) -> str:
    """Return the single canonical public image for a CMS article.

    A manually uploaded/generated CMS header is always authoritative for the
    article page, Thinking thumbnails/featured cards and social/share metadata.
    The generated social card is only a fallback when the article has no header.
    """
    header = effective_header_image_url(article)
    return header or cms_social_image_url(article)


def cms_feature_image_meta(article: CmsArticle) -> tuple[str, str, int, int]:
    """Return canonical image URL plus Open Graph media metadata."""
    header = effective_header_image_url(article)
    if header:
        # Repository-backed Friday covers are 1200 x 627 PNGs, not WebP.
        # Keep accurate Open Graph metadata for social cards and crawlers.
        from thinking_weekly_brief import is_weekly_brief
        if is_weekly_brief(article) and not article.header_image_url:
            return header, "image/png", CMS_SOCIAL_SIZE[0], CMS_SOCIAL_SIZE[1]
        if article.header_image_url:
            extension = parse.urlsplit(header).path.lower()
            if extension.endswith((".jpg", ".jpeg")):
                # The 23 Nov 2026 owner-approved investment cover is a 1672×941
                # JPEG, not the 1600×900 WebP produced by the CMS fallback.
                if (article.slug == "enterprise-ai-explained-beyond-models-and-agents"
                        and "/enterprise_ai_investment_20261123_v1/" in extension):
                    return header, "image/jpeg", 1672, 941
                return header, "image/jpeg", HEADER_IMAGE_SIZE[0], HEADER_IMAGE_SIZE[1]
            if extension.endswith(".png"):
                return header, "image/png", HEADER_IMAGE_SIZE[0], HEADER_IMAGE_SIZE[1]
        return header, "image/webp", HEADER_IMAGE_SIZE[0], HEADER_IMAGE_SIZE[1]
    return cms_social_image_url(article), "image/png", CMS_SOCIAL_SIZE[0], CMS_SOCIAL_SIZE[1]


def _social_font(size: int, *, bold: bool = False, serif: bool = False, italic: bool = False):
    candidates: list[Path] = []
    if serif:
        if italic:
            candidates.append(Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"))
        candidates.append(Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"))
    else:
        if bold:
            candidates.append(Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
        candidates.append(Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
    for path in candidates:
        if path.exists():
            try:
                return ImageFont.truetype(str(path), size=size)
            except OSError:
                pass
    return ImageFont.load_default()


def _wrap_social_text(draw: ImageDraw.ImageDraw, text: str, font, max_width: int, max_lines: int) -> list[str]:
    words = re.sub(r"\s+", " ", text or "").strip().split()
    if not words:
        return []
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        width = draw.textbbox((0, 0), candidate, font=font)[2]
        if current and width > max_width:
            lines.append(current)
            current = word
            if len(lines) >= max_lines:
                break
        else:
            current = candidate
    if len(lines) < max_lines and current:
        lines.append(current)
    if len(lines) == max_lines:
        consumed = " ".join(lines)
        if len(consumed) < len(" ".join(words)):
            last = lines[-1].rstrip(" ,.;:-")
            while last and draw.textbbox((0, 0), last + "…", font=font)[2] > max_width:
                last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
            lines[-1] = last + "…"
    return lines


def _draw_social_arrow(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int], color: tuple[int, int, int], width: int = 3) -> None:
    draw.line((start, end), fill=color, width=width)
    ex, ey = end
    sx, sy = start
    angle = math.atan2(ey - sy, ex - sx)
    length = 11
    wing = 0.55
    p1 = (ex - length * math.cos(angle - wing), ey - length * math.sin(angle - wing))
    p2 = (ex - length * math.cos(angle + wing), ey - length * math.sin(angle + wing))
    draw.polygon([(ex, ey), p1, p2], fill=color)


def render_cms_social_image(article: CmsArticle) -> bytes:
    """Render a crawler-safe, article-specific Open Graph card for CMS articles."""
    if article.kind == "Executive Briefing":
        return _render_executive_social_image(article)
    width, height = CMS_SOCIAL_SIZE
    navy = (7, 22, 39)
    navy_2 = (10, 42, 70)
    grid = (20, 66, 96)
    white = (247, 249, 252)
    muted = (190, 205, 220)
    cyan = (49, 211, 236)
    gold = (242, 183, 90)
    copper = (230, 170, 125)

    image = Image.new("RGB", CMS_SOCIAL_SIZE, navy)
    draw = ImageDraw.Draw(image)

    for y in range(height):
        ratio = y / max(1, height - 1)
        r = int(navy[0] * (1 - ratio) + navy_2[0] * ratio)
        g = int(navy[1] * (1 - ratio) + navy_2[1] * ratio)
        b = int(navy[2] * (1 - ratio) + navy_2[2] * ratio)
        draw.line((0, y, width, y), fill=(r, g, b))
    for x in range(0, width, 48):
        draw.line((x, 0, x, height), fill=grid, width=1)
    for y in range(0, height, 48):
        draw.line((0, y, width, y), fill=grid, width=1)

    label_font = _social_font(17, bold=True)
    title_font = _social_font(48, bold=True)
    body_font = _social_font(22)
    small_font = _social_font(15, bold=True)
    signature_font = _social_font(23, serif=True, italic=True)

    draw.text((68, 52), "PEOPLE · DATA · AI · REAL IMPACT", font=label_font, fill=muted)

    title = article.social_title or article.title
    title_lines = _wrap_social_text(draw, title, title_font, 650, 4)
    y = 112
    for line in title_lines:
        fill = cyan if ("Starts Working" in line or "Working" in line and "AI" in title) else white
        draw.text((68, y), line, font=title_font, fill=fill)
        y += 57

    description = article.social_description or article.subtitle or article.meta_description or article.excerpt
    desc_lines = _wrap_social_text(draw, _trim_sentence(description, 185), body_font, 650, 3)
    y += 10
    for line in desc_lines:
        draw.text((70, y), line, font=body_font, fill=muted)
        y += 31

    topic = (article.category or "Enterprise AI").upper()
    draw.text((70, height - 56), f"{article.kind.upper()} · {topic}", font=small_font, fill=copper)

    # Right-hand visual: human-assisted work becomes an autonomous agent
    # connected to data, workflows, decisions and exception handling.
    cx, cy = 915, 318
    draw.ellipse((748, 145, 1110, 507), outline=(35, 146, 183), width=2)
    draw.ellipse((772, 169, 1086, 483), outline=(24, 102, 139), width=2)

    # Human / assisted-work node.
    draw.rounded_rectangle((720, 250, 795, 325), radius=10, outline=cyan, width=2, fill=(10, 53, 79))
    draw.ellipse((744, 263, 769, 288), outline=white, width=2)
    draw.arc((738, 281, 775, 315), 200, 340, fill=white, width=2)
    _draw_social_arrow(draw, (798, 287), (846, 303), cyan, 3)

    # Agent core.
    draw.polygon([(915, 236), (982, 274), (915, 312), (848, 274)], fill=(17, 111, 148), outline=cyan)
    draw.polygon([(848, 274), (915, 312), (915, 394), (848, 356)], fill=(9, 77, 111), outline=cyan)
    draw.polygon([(982, 274), (915, 312), (915, 394), (982, 356)], fill=(118, 82, 38), outline=gold)
    draw.ellipse((899, 294, 931, 326), fill=gold)
    draw.line((915, 288, 915, 332), fill=white, width=3)
    draw.line((893, 310, 937, 310), fill=white, width=3)

    # Connected enterprise nodes.
    nodes = [
        ((1030, 190, 1090, 250), "D", cyan),
        ((1065, 285, 1125, 345), "↗", cyan),
        ((1025, 388, 1085, 448), "!", gold),
        ((790, 390, 850, 450), "✓", cyan),
    ]
    for box, symbol, color in nodes:
        draw.rounded_rectangle(box, radius=9, outline=color, width=2, fill=(10, 53, 79))
        font = _social_font(25, bold=True)
        bbox = draw.textbbox((0, 0), symbol, font=font)
        tx = (box[0] + box[2] - (bbox[2] - bbox[0])) / 2
        ty = (box[1] + box[3] - (bbox[3] - bbox[1])) / 2 - 2
        draw.text((tx, ty), symbol, font=font, fill=white)

    _draw_social_arrow(draw, (980, 286), (1027, 223), white, 2)
    _draw_social_arrow(draw, (982, 315), (1062, 315), white, 2)
    _draw_social_arrow(draw, (979, 344), (1027, 418), white, 2)
    _draw_social_arrow(draw, (850, 350), (834, 389), white, 2)

    draw.text((1010, 527), "Jair Ribeiro", font=signature_font, fill=white)
    draw.line((1012, 560, 1122, 560), fill=cyan, width=2)

    output = BytesIO()
    image.save(output, format="PNG", optimize=True)
    return output.getvalue()



def _render_executive_social_image(article: CmsArticle) -> bytes:
    """Original capability-and-decision illustration, not the generic agent motif."""
    if article.slug == "seven-questions-for-better-ai-decisions":
        from executive_questions_visuals import social_image
        return social_image(article, _social_font, _wrap_social_text)
    width, height = CMS_SOCIAL_SIZE
    image = Image.new("RGB", CMS_SOCIAL_SIZE, (12, 28, 45))
    draw = ImageDraw.Draw(image)
    navy = (12, 28, 45)
    white = (249, 247, 243)
    muted = (185, 199, 209)
    copper = (226, 169, 123)
    for y in range(height):
        blend = y / max(1, height - 1)
        draw.line((0, y, width, y), fill=(int(12 + blend * 11), int(28 + blend * 18), int(45 + blend * 20)))
    draw.line((68, 87, 1134, 87), fill=(100, 117, 130), width=1)
    draw.text((70, 47), "EXECUTIVE AI BRIEFINGS  /  01", font=_social_font(19, bold=True), fill=copper)
    title = article.social_title or article.title
    y = 126
    title_font = _social_font(49, serif=True)
    for line in _wrap_social_text(draw, title, title_font, 625, 4):
        draw.text((70, y), line, font=title_font, fill=white)
        y += 64
    subtitle = "The right capability. The right autonomy. A defensible business decision."
    for line in _wrap_social_text(draw, subtitle, _social_font(22), 625, 3):
        draw.text((72, y + 20), line, font=_social_font(22), fill=muted)
        y += 32
    labels = ["PREDICT", "INTERPRET", "GENERATE", "GROUND", "ACT", "GOVERN"]
    for index, label in enumerate(labels):
        col = index % 2
        row = index // 2
        x1 = 764 + col * 189
        y1 = 133 + row * 118
        x2, y2 = x1 + 174, y1 + 101
        draw.rounded_rectangle((x1, y1, x2, y2), radius=8,
                               fill=(24, 50, 67), outline=copper if index == 5 else (70, 110, 131), width=2)
        font = _social_font(18, bold=True)
        w = draw.textbbox((0, 0), label, font=font)[2]
        draw.text(((x1 + x2 - w) / 2, y1 + 40), label, font=font, fill=white)
    draw.line((760, 516, 1126, 516), fill=copper, width=2)
    draw.text((764, 530), "BUSINESS OWNER  ·  EVIDENCE  ·  VALUE", font=_social_font(14), fill=muted)
    draw.text((71, 562), "Jair Ribeiro  ·  Enterprise AI & Data Leadership",
              font=_social_font(20, serif=True), fill=white)
    output = BytesIO()
    image.save(output, format="PNG", optimize=True)
    return output.getvalue()


def _cms_fallback_cover(article: CmsArticle, css_class: str) -> str:
    if article.kind == "Executive Briefing" and article.slug == "seven-questions-for-better-ai-decisions":
        from executive_questions_visuals import cover
        return cover(article, css_class)
    subtitle = article.subtitle or article.excerpt
    if article.kind == "Executive Briefing":
        return f'''<div class="{escape(css_class, quote=True)} cms-fallback-cover cms-briefing-cover" role="img" aria-label="{escape(article.header_image_alt or article.title, quote=True)}">
<div class="cms-cover-copy"><span>Executive AI Briefings · 01</span><strong>{escape(article.title)}</strong><p>Capabilities, ownership, autonomy and business value.</p></div>
<div class="cms-briefing-visual" aria-hidden="true"><span>FROM CAPABILITY TO DECISION</span>
<div class="cms-briefing-tiles"><i>Predict</i><i>Interpret</i><i>Generate</i><i>Ground</i><i>Act</i><i>Govern</i></div>
<small>Business owner · Evidence · Value</small></div></div>'''
    return f'''<div class="{escape(css_class, quote=True)} cms-fallback-cover" role="img" aria-label="{escape(article.header_image_alt or article.title, quote=True)}">
<div class="cms-cover-copy"><span>People · Data · AI · Real Impact</span><strong>{escape(article.title)}</strong><p>{escape(subtitle)}</p></div>
<div class="cms-cover-network" aria-hidden="true"><i>AI</i><b>CIO</b><b>CDO</b><b>Business</b><b>Risk</b><b>HR</b><b>CoE</b></div>
</div>'''


CMS_FALLBACK_CSS = '''<style>
.cms-fallback-cover{position:relative;overflow:hidden;min-width:0;width:100%;max-width:100%;box-sizing:border-box;min-height:330px;aspect-ratio:2/1;background:radial-gradient(circle at 82% 28%,rgba(255,185,118,.28),transparent 26%),linear-gradient(122deg,#07182b 0%,#173750 62%,#7b6658 100%);color:#fff;border:1px solid rgba(255,255,255,.17);box-shadow:0 20px 48px rgba(0,0,0,.20)}
.cms-cover-copy{position:absolute;left:5%;top:9%;width:55%;max-width:calc(100% - 32px);min-width:0;z-index:2}.cms-cover-copy span{display:block;font:750 11px/1.2 Arial,sans-serif;letter-spacing:.18em;text-transform:uppercase;color:#c9d7e3;margin-bottom:34px}.cms-cover-copy strong{display:block;max-width:100%;overflow-wrap:anywhere;font:650 clamp(28px,4.1vw,58px)/1.02 Georgia,serif;letter-spacing:-.025em}.cms-cover-copy p{max-width:700px;margin:20px 0 0;overflow-wrap:anywhere;font:400 clamp(13px,1.45vw,20px)/1.42 Arial,sans-serif;color:#e4ebef}
.cms-cover-network{position:absolute;right:4%;bottom:8%;width:34%;height:72%;border:1px solid rgba(255,255,255,.16);border-radius:50%}.cms-cover-network:before,.cms-cover-network:after{content:"";position:absolute;left:50%;top:50%;width:86%;height:1px;background:rgba(255,255,255,.30);transform:translate(-50%,-50%) rotate(30deg)}.cms-cover-network:after{transform:translate(-50%,-50%) rotate(-30deg)}.cms-cover-network i{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);display:grid;place-items:center;width:86px;height:86px;border-radius:50%;background:#f1eee8;color:#132331;font:800 30px/1 Arial,sans-serif;font-style:normal;z-index:2}.cms-cover-network b{position:absolute;padding:8px 11px;border:1px solid rgba(255,255,255,.35);background:rgba(7,24,43,.75);font:650 11px/1 Arial,sans-serif;letter-spacing:.04em}.cms-cover-network b:nth-of-type(1){left:7%;top:13%}.cms-cover-network b:nth-of-type(2){right:9%;top:10%}.cms-cover-network b:nth-of-type(3){right:-2%;top:45%}.cms-cover-network b:nth-of-type(4){right:8%;bottom:9%}.cms-cover-network b:nth-of-type(5){left:10%;bottom:8%}.cms-cover-network b:nth-of-type(6){left:-3%;top:46%}

.cms-briefing-cover{min-height:410px;aspect-ratio:2.1/1;background:linear-gradient(115deg,#081b30 0%,#16364b 69%,#36536a 100%)}
.cms-briefing-cover .cms-cover-copy{left:5%;top:10%;width:52%}
.cms-briefing-cover .cms-cover-copy span{color:#efbe96;margin-bottom:22px}
.cms-briefing-cover .cms-cover-copy strong{font:500 clamp(31px,3.4vw,49px)/1.08 Georgia,serif}
.cms-briefing-cover .cms-cover-copy p{font-size:clamp(13px,1.25vw,16px);line-height:1.6}
.cms-briefing-visual{position:absolute;right:4%;top:17%;width:36%;display:flex;flex-direction:column;gap:17px;color:#fff}
.cms-briefing-visual>span{font:750 10px/1.3 Arial,sans-serif;letter-spacing:.14em;color:#efbe96}
.cms-briefing-tiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}
.cms-briefing-tiles i{display:flex;align-items:center;justify-content:center;min-height:61px;padding:8px;background:#1c465c;border:1px solid rgba(235,194,163,.48);font:700 clamp(11px,1.1vw,15px)/1.2 Arial,sans-serif;font-style:normal}
.cms-briefing-tiles i:last-child{border-color:#efbe96;background:#705842}
.cms-briefing-visual small{font:650 11px/1.4 Arial,sans-serif;letter-spacing:.03em;color:#cbd8e1}
@media(max-width:760px){.cms-briefing-cover{min-height:520px}.cms-briefing-cover .cms-cover-copy{top:7%;width:91%}.cms-briefing-cover .cms-cover-copy strong{font-size:clamp(29px,7vw,39px)}.cms-briefing-visual{left:5%;right:5%;width:90%;top:auto;bottom:7%;gap:10px}.cms-briefing-tiles i{min-height:42px}.cms-briefing-visual>span,.cms-briefing-visual small{display:none}}
@media(max-width:760px){.cms-fallback-cover{min-height:390px;aspect-ratio:auto}.cms-cover-copy{width:88%}.cms-cover-network{opacity:.28;width:58%;right:-12%}.cms-cover-copy strong{font-size:34px}}
</style>'''


def _share_footer(article: CmsArticle) -> str:
    from site_campaign_links import article_distribution_link, linkedin_share_url
    canonical = article_url(article)
    campaign = "weekly_ai" if article.slug.startswith("weekly-ai-") else "thinking"
    # The preview route remains available for LinkedInBot/Open Graph.
    # Human-facing X, email and copied links go straight to Streamlit's root.
    linkedin_target = article_distribution_link(
        canonical, "linkedin", campaign=campaign, content_slug=article.slug, preview=True
    )
    x_target = article_distribution_link(canonical, "x", campaign=campaign, content_slug=article.slug)
    email_target = article_distribution_link(canonical, "email", campaign=campaign, content_slug=article.slug)
    reader_url = f"{BASE_URL}/{article_relative_url(article)}"
    linkedin = linkedin_share_url(linkedin_target)
    x_url = "https://twitter.com/intent/tweet?" + parse.urlencode({"url": x_target, "text": article.social_title or article.title})
    mailto = "mailto:?" + parse.urlencode({"subject": article.social_title or article.title, "body": f"{article.social_description or article.excerpt}\n\n{email_target}"})
    browse_url = "?page=briefings" if article.kind == "Executive Briefing" else "?page=thinking"
    browse_label = "More Executive AI Briefings" if article.kind == "Executive Briefing" else "More Thinking"
    return f'''<section class="article-share"><div class="article-share-grid"><div><p class="eyebrow">Share this article</p><h3>Useful for someone working through the same decision?</h3><p>Share it directly, or copy the permanent article link.</p></div><div class="share-actions"><a class="share-btn primary" href="{escape(linkedin, quote=True)}" target="_blank" rel="noopener noreferrer" data-hq-event="article_share_linkedin">LinkedIn ↗</a><a class="share-btn" href="{escape(x_url, quote=True)}" target="_blank" rel="noopener noreferrer" data-hq-event="article_share_x">X ↗</a><a class="share-btn" href="{escape(mailto, quote=True)}" data-hq-event="article_share_email">Email</a><button class="share-btn" type="button" data-copy-url="{escape(reader_url, quote=True)}" data-hq-event="article_share_copy">Copy link</button></div></div><div class="share-meta"><span>{escape(article.kind_topic)}</span><span>·</span><span>{escape(article.published_label)}</span><span>·</span><a href="{browse_url}" target="_self">{browse_label}</a><span class="share-copy-status" data-copy-status></span></div></section>'''



def _safe_share_footer(article: CmsArticle) -> str:
    """Keep published content readable when optional distribution links fail."""
    try:
        return _share_footer(article)
    except ValueError:
        # A malformed or newly introduced canonical path should never take
        # down a published article or Executive Briefing.
        import logging
        logging.getLogger(__name__).exception(
            "Article distribution links failed for slug %s", article.slug
        )
        reader = f"{BASE_URL}/{article_relative_url(article)}"
        return (
            '<section class="article-share"><div class="share-actions">'
            '<button class="share-btn" type="button" '
            f'data-copy-url="{escape(reader, quote=True)}" '
            'data-hq-event="article_share_copy">Copy article link</button>'
            '</div></section>'
        )


def render_cms_article(article: CmsArticle) -> str:
    """Apply the shared editorial footer to all CMS reading experiences."""
    from editorial_newsletter_footer import append_newsletter_footer
    return append_newsletter_footer(_render_cms_article(article))


def _render_cms_article(article: CmsArticle) -> str:
    from thinking_weekly_brief import is_weekly_brief, render_weekly_brief_article
    if is_weekly_brief(article):
        from weekly_ai_reader_access import weekly_ai_is_premium
        if weekly_ai_is_premium(article):
            # An early-access issue's full source text and audio controls must not
            # reach anonymous HTML, even if a deep link is opened directly.
            from page_reader_native import _session
            reader_session, reader_identity = _session()
            if not reader_session or not reader_identity:
                from weekly_ai_reader_preview import render_current_week_public_preview
                return render_current_week_public_preview(article)
        return render_weekly_brief_article(article, _safe_share_footer(article))
    # The latest published Article stays Premium, and even superseded
    # Articles must complete their first seven days before becoming public.
    # Withhold the full CMS body from anonymous HTML until both are satisfied.
    from article_access import article_is_locked
    if article_is_locked(article):
        from page_reader_native import _session
        reader_session, reader_identity = _session()
        if not reader_session or not reader_identity:
            from article_reader_preview import render_public_article_preview
            return render_public_article_preview(
                article, article_read_metadata(article, _public_reads_or_none())
            )
    from site_components import footer, nav, opportunity, journey_next
    from thinking_core import THINKING_CSS
    from article_reader_video import render_article_video

    read_counts = _public_reads_or_none()
    read_metadata = article_read_metadata(article, read_counts)
    image = ""
    header_image_url = reader_header_image_src(article)
    if header_image_url:
        image = f'''<div class="cms-article-image"><img src="{escape(header_image_url, quote=True)}" alt="{escape(article.header_image_alt or article.title, quote=True)}" loading="eager" decoding="async"></div>'''
    elif article.legacy_key:
        try:
            from page_thinking import _image
            image = _image(article.legacy_key, "article-cover")
        except Exception:
            image = _cms_fallback_cover(article, "cms-article-image")
    else:
        image = _cms_fallback_cover(article, "cms-article-image")

    # Editorial reader headers use one visible title. Real editorial artwork
    # takes precedence; text remains the accessible heading. Articles without
    # artwork retain the ordinary readable text hero, not a duplicate fallback.
    from article_access import is_editorial_article
    editorial = is_editorial_article(article)
    cover_first = editorial and bool(header_image_url)
    if editorial and not cover_first:
        image = ""
    hero_class = "article-hero article-cover-first" if cover_first else "article-hero"
    heading_class = ' class="article-heading-sr"' if cover_first else ""
    deck_class = "standfirst article-heading-sr" if cover_first else "standfirst"

    tags = ""
    if article.show_tags_publicly and article.hashtags:
        tags = '<div class="themebar">' + ''.join(f'<span>{escape(tag)}</span>' for tag in article.hashtags) + '</div>'

    source = ""
    if article.source_url:
        source = f'''<p class="cms-source"><a href="{escape(article.source_url, quote=True)}" target="_blank" rel="noopener">Original publication ↗</a></p>'''

    aside = article.aside_html.strip()
    if not aside:
        keyword_lines = ''.join(f'<div>{escape(keyword)}</div>' for keyword in article.keywords[:5])
        aside = f'''<span>{escape(article.category or "Article")}</span><strong>{read_metadata}</strong><div class="article-questions">{keyword_lines}</div><p>Published in Jair Ribeiro's selected Thinking portfolio.</p>'''

    questions_styles = ""
    if article.kind == "Executive Briefing" and article.slug == "seven-questions-for-better-ai-decisions":
        from executive_questions_visuals import QUESTIONS_STYLES
        questions_styles = QUESTIONS_STYLES

    briefing_back_href = "?page=briefings" if article.kind == "Executive Briefing" else "?page=thinking"
    briefing_back_text = "← Back to Executive AI Briefings" if article.kind == "Executive Briefing" else "← Back to Thinking"

    css = '''<style>
.cms-article-image{margin:26px 0 0}.cms-article-image img{display:block;width:100%;max-height:620px;object-fit:cover;border:1px solid rgba(255,255,255,.16);box-shadow:0 20px 48px rgba(0,0,0,.22)}
.cms-source{margin-top:28px!important;padding-top:18px;border-top:1px solid var(--line)}.cms-source a{font-size:11px;font-weight:850;text-decoration:none}.article-signature{margin:38px 0 0;padding-top:18px;border-top:1px solid var(--line)}.article-signature a{color:var(--copper)!important;text-decoration:none!important;font:600 19px/1.2 Georgia,serif}.article-signature a:hover{text-decoration:underline!important}.article-body h3{margin:34px 0 14px;font:500 26px/1.15 Georgia,serif}.article-body ul,.article-body ol{margin:0 0 24px;padding-left:24px;color:#343b43;font-size:16px;line-height:1.75}.article-body li{margin:7px 0}.article-body hr{border:0;border-top:1px solid var(--line);margin:34px 0}
</style>'''

    if article.kind == "Executive Briefing":
        # Withhold the full edition *before* generating HTML for an anonymous
        # browser. Never render the complete CMS body and merely hide it with
        # CSS, HTML details, or an overlay: that leaks all editorial content.
        from briefing_reader_access import briefing_is_locked
        if briefing_is_locked(article):
            from page_reader_native import _session
            reader_session, reader_identity = _session()
            if not reader_session or not reader_identity:
                from briefing_reader_preview import render_public_briefing_preview
                from briefing_related_navigation import insert_related_navigation
                preview = render_public_briefing_preview(article, read_metadata)
                try:
                    recommendations = fetch_published_articles()
                except (RuntimeError, ValueError, TimeoutError):
                    recommendations = ()
                return insert_related_navigation(preview, article, recommendations)
        # Preserve CMS publication and sources, but offer a concise executive
        # decision view before optional supporting depth.
        from page_executive_briefings import executive_briefing_article
        from briefing_related_navigation import insert_related_navigation
        reader = executive_briefing_article(
            article=article,
            read_metadata=read_metadata,
            image=image,
            tags=tags,
            source=source,
            share_footer=_safe_share_footer(article),
            cms_css=CMS_FALLBACK_CSS + css,
        )
        # Normalize legacy headings at display time without touching CMS fields
        # or invalidating article fingerprints that bind approved artwork.
        from briefing_editorial_labels import normalize_leadership_decision_label
        reader = normalize_leadership_decision_label(reader)
        # This is the single insertion point for all independent reader styles.
        # Recommendations are restricted to published Executive Briefings only.
        try:
            available = fetch_published_articles()
        except (RuntimeError, ValueError, TimeoutError):
            available = ()
        return insert_related_navigation(reader, article, available)

    from sweden_article_media import inline_reader_images
    body_html = inline_reader_images(article.slug, article.content_html)
    return f'''{THINKING_CSS}{CMS_FALLBACK_CSS}{css}{questions_styles}{nav("thinking")}<main><section class="{hero_class}"><div class="container"><a class="article-back" href="{briefing_back_href}" target="_self">{briefing_back_text}</a><div class="article-meta">{escape(article.kind_topic)}</div><h1{heading_class}>{escape(article.title)}</h1><p class="{deck_class}">{escape(article.subtitle or article.excerpt)}</p><div class="article-date">{read_metadata}</div>{image}</div></section>{render_article_video(article)}<section class="section paper"><div class="container article-layout"><article class="article-body">{body_html}{tags}{source}{_safe_share_footer(article)}</article><aside class="article-aside">{aside}</aside></div></section>{journey_next("article")}{opportunity()}</main>{footer()}'''


def select_auto_featured_article(
    articles: list[CmsArticle],
    read_counts: dict[str, int] | None,
    *,
    as_of: datetime | None = None,
) -> CmsArticle | None:
    """Latest newly published article for 24h; otherwise the most-read.

    Mirrors the scheduled database selection. Counts are distinct article
    browser-session visits; ties are settled by publication time and UUID.
    Weekly AI belongs in its own featured section and is excluded.
    """
    eligible = [
        article for article in articles
        if article.status == "published"
        and article.kind != "Weekly Brief"
        and article.category != "Weekly AI"
    ]
    if not eligible:
        return None

    current = as_of or datetime.now(timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)

    def published_time(article: CmsArticle) -> datetime:
        try:
            date = datetime.fromisoformat(article.published_at.replace("Z", "+00:00"))
            if date.tzinfo is None:
                date = date.replace(tzinfo=timezone.utc)
            return date.astimezone(timezone.utc)
        except (ValueError, TypeError, AttributeError):
            return datetime.min.replace(tzinfo=timezone.utc)

    recent = [
        article for article in eligible
        if published_time(article) <= current < published_time(article) + timedelta(hours=24)
    ]
    sort_key = lambda article: (published_time(article), article.id or "")
    if recent:
        return max(recent, key=sort_key)

    if read_counts is not None:
        return max(
            eligible,
            key=lambda article: (int(read_counts.get(article.slug, 0)), *sort_key(article)),
        )

    # A reporting outage must not invent popular articles: retain the last
    # database-reconciled highlight, falling back to the newest publication.
    return max((article for article in eligible if article.featured), key=sort_key, default=None) or max(eligible, key=sort_key)


def inject_cms_landing(document: str, *, listing_page: int | str | None = None) -> str:
    published = list(fetch_published_articles())
    from thinking_weekly_brief import is_weekly_brief
    from article_access import article_is_locked
    from thinking_collection_catalogs import inject_thinking_collections
    # Rank every published article, including the older CMS-migrated essays.
    cms_articles = [article for article in published if not is_weekly_brief(article) and article.kind != "Executive Briefing"]
    read_counts = _public_reads_or_none()
    # Three parallel formats now share one editorial layout. Use the same CMS
    # records and read totals, rather than inserting a separate Weekly AI hero.
    document = inject_thinking_collections(document, published, read_counts=read_counts)
    # Use the same canonical highlight on Thinking and Home.
    featured = select_auto_featured_article(cms_articles, read_counts)
    legacy_feature_placeholder = '<article class="featured-thinking">' in document

    if featured is not None and legacy_feature_placeholder:
        featured_image = ""
        featured_header_url = featured.header_image_url
        if featured_header_url:
            featured_image = (
                f'<div class="thinking-thumb cms-thinking-thumb">'
                f'<img src="{escape(featured_header_url, quote=True)}" '
                f'alt="{escape(featured.header_image_alt or featured.title, quote=True)}" '
                f'loading="eager" decoding="async"></div>'
            )
        elif featured.legacy_key:
            # Earlier articles use their original branded visuals when promoted
            # by readership, not the generic CMS fallback illustration.
            try:
                from page_thinking import _image
                featured_image = _image(featured.legacy_key, "thinking-thumb cms-thinking-thumb")
            except (ImportError, KeyError, ValueError):
                featured_image = _cms_fallback_cover(featured, "thinking-thumb cms-thinking-thumb")
        else:
            featured_image = _cms_fallback_cover(featured, "thinking-thumb cms-thinking-thumb")
        featured_copy = featured.subtitle or featured.excerpt
        featured_link_label = "Read executive summary →" if article_is_locked(featured, published=published) else "Read the article →"
        featured_html = (
            f'<article class="featured-thinking cms-featured-thinking">{featured_image}'
            f'<div class="kicker">{escape(featured.kind_topic)}</div>'
            f'<h2>{escape(featured.title)}</h2>'
            f'<p>{escape(featured_copy)}</p>'
            f'<a class="read-live" href="{escape(article_relative_url(featured), quote=True)}" '
            f'target="_self" data-hq-event="cms_featured_article_open">{featured_link_label}</a>'
            f'<div class="meta">{escape(featured.published_label)} · '
            f'{escape(featured.topic)} · {featured.read_minutes} min · {article_read_count_label(featured.slug, read_counts)}</div></article>'
        )
        document = re.sub(
            r'<article class="featured-thinking">.*?</article>',
            lambda _match: featured_html,
            document,
            count=1,
            flags=re.S,
        )

    articles = [
        article for article in cms_articles
        if featured is None or article.slug != featured.slug
    ]
    # Stable descending sort retains the publication-date order for ties.
    # Never suggest a ranking or invent zeros during a metrics outage.
    if read_counts is not None:
        articles.sort(key=lambda article: read_counts.get(article.slug, 0), reverse=True)

    # Shareable article-page URLs; page numbers clamp as the catalogue grows.
    from thinking_core import query_value
    raw_page = query_value("articles_page") if listing_page is None else listing_page
    page_size = 6
    pages = max(1, math.ceil(len(articles) / page_size))
    try:
        page = max(1, min(int(raw_page), pages))
    except (ValueError, TypeError, OverflowError):
        page = 1
    offset = (page - 1) * page_size
    listed_articles = articles[offset:offset + page_size]

    def page_link(number: int, caption: str) -> str:
        return (
            f'<a href="?page=thinking&amp;articles_page={number}#articles-catalog" '
            f'target="_self" data-hq-event="thinking_catalog_page" data-catalog-page="{number}">'
            f'{caption}</a>'
        )

    page_controls = []
    if page > 1:
        page_controls.append(page_link(page - 1, "← Previous"))
    visible_pages = set(range(max(1, page - 1), min(pages, page + 1) + 1))
    visible_pages.update((1, pages))
    previous = 0
    for number in sorted(visible_pages):
        if previous and number - previous > 1:
            page_controls.append('<span class="catalog-page-ellipsis" aria-hidden="true">…</span>')
        if number == page:
            page_controls.append(f'<span class="catalog-page-current" aria-current="page">{number}</span>')
        else:
            page_controls.append(page_link(number, str(number)))
        previous = number
    if page < pages:
        page_controls.append(page_link(page + 1, "Next →"))

    shown = f'Showing {offset + 1}–{offset + len(listed_articles)} of {len(articles)} articles' if articles else 'No additional articles'
    pagination = (
        '<div class="cms-catalog-footer"><p>' + shown + ' · Six per page'
        + (' · Highlighted article shown separately' if featured else '')
        + '</p><nav class="cms-pagination" aria-label="Article pages">'
        + ''.join(page_controls) + '</nav></div>'
    )

    cards = []
    for article in listed_articles:
        access_label = " · Early access" if article_is_locked(article, published=published) else " · Open access"
        thumb = ""
        card_header_url = article.header_image_url
        if card_header_url:
            thumb = (
                f'<div class="cms-thinking-thumb"><img '
                f'src="{escape(card_header_url, quote=True)}" '
                f'alt="{escape(article.header_image_alt or article.title, quote=True)}" '
                f'loading="lazy" decoding="async"></div>'
            )
        elif article.legacy_key:
            # Preserve the artwork of CMS-migrated legacy essays.
            try:
                from page_thinking import _image
                thumb = _image(article.legacy_key, "thinking-thumb cms-thinking-thumb")
            except (ImportError, KeyError, ValueError):
                thumb = _cms_fallback_cover(article, "cms-thinking-thumb")
        else:
            thumb = _cms_fallback_cover(article, "cms-thinking-thumb")
        cards.append(
            f'<a class="recent-card cms-article-card" href="{escape(article_relative_url(article), quote=True)}" '
            f'target="_self" data-hq-event="cms_article_open" '
            f'data-hq-content-slug="{escape(article.slug, quote=True)}">{thumb}'
            '<div class="cms-article-card-body">'
            f'<div class="kicker">{escape(article.kind_topic)}</div>'
            f'<h3>{escape(article.title)}</h3>'
            f'<p class="cms-article-excerpt">{escape(article.excerpt)}</p>'
            f'<div class="read">{article_read_metadata(article, read_counts)}{access_label} →</div>'
            '</div></a>'
        )
    # Small editorial feature directly under the heading, following the same
    # article selection as the Home feature. Not repeated in the six-card list.
    highlight_html = ""
    if featured is not None and not legacy_feature_placeholder:
        href = escape(article_relative_url(featured), quote=True)
        slug = escape(featured.slug, quote=True)
        art_url = cms_feature_image_url(featured)
        if art_url.startswith((f"{MEDIA_ORIGIN}/cms-header/", f"{MEDIA_ORIGIN}/cms-social/")):
            art_url = ""
        image = (
            f'<img src="{escape(art_url, quote=True)}" '
            f'alt="{escape(featured.header_image_alt or featured.title, quote=True)}" '
            'loading="lazy" decoding="async">'
            if art_url else '<span class="home-featured-art-fallback">AI · Data · Leadership</span>'
        )
        highlight_cta = "Read executive summary" if article_is_locked(featured, published=published) else "Read highlighted article"
        highlight_html = (
            '<div class="cms-thinking-highlight" data-analytics-section="thinking-featured-article">'
            '<div class="home-featured-topline"><p class="eyebrow">Highlighted article</p>'
            '<p>A perspective from my latest writing and reader interest.</p></div>'
            '<article class="home-featured-story">'
            f'<a class="home-featured-media" href="{href}" target="_self" '
            f'data-hq-event="thinking_highlight_image" data-hq-content-slug="{slug}" '
            f'aria-label="Read {escape(featured.title, quote=True)}">{image}</a>'
            '<div class="home-featured-copy">'
            f'<p class="home-featured-kind">{escape(featured.kind_topic)}</p>'
            f'<h3><a href="{href}" target="_self" data-hq-event="thinking_highlight_title" '
            f'data-hq-content-slug="{slug}">{escape(featured.title)}</a></h3>'
            f'<p class="home-featured-deck">{escape(featured.subtitle or featured.excerpt)}</p>'
            f'<p class="home-featured-date">{escape(featured.published_label)} · '
            f'{featured.read_minutes} min read</p>'
            f'<a class="home-featured-read" href="{href}" target="_self" '
            f'data-hq-event="thinking_highlight_open" data-hq-content-slug="{slug}">'
            f'{highlight_cta} <span aria-hidden="true">→</span></a>'
            '</div></article></div>'
        )


    # Curated, stable editorial entry points: these communicate managerial
    # judgment, rather than recycling whatever happens to be newest or most-read.
    # Exclude the current dynamic highlight to avoid showing the same story twice.
    reading_paths = (
        ("Governance that operates", "ai-governance-becomes-real-when-accountability-becomes-operational",
         "How ownership, lifecycle decisions and risk controls work together."),
        ("Portfolio judgment", "from-ai-use-case-list-to-investable-portfolio",
         "How to decide what deserves investment, what needs proof and what should stop."),
        ("Human judgment & adoption", "when-your-best-people-disagree-with-the-ai",
         "How to handle disagreement between domain experts and AI recommendations."),
        ("Operating productivity", "ai-can-make-every-team-faster-and-still-leave-the-business-slow",
         "Why faster tasks do not necessarily create a faster business process."),
    )
    by_slug = {article.slug: article for article in cms_articles}
    reading_cards = []
    for label, slug, description in reading_paths:
        article = by_slug.get(slug)
        if article is None or (featured is not None and featured.slug == slug):
            continue
        reading_cards.append(
            f'<a class="editorial-reading-card" href="{escape(article_relative_url(article), quote=True)}" '
            f'target="_self" data-hq-event="thinking_editorial_path" '
            f'data-hq-content-slug="{escape(article.slug, quote=True)}">'
            f'<span>{escape(label)}</span><strong>{escape(article.title)}</strong>'
            f'<small>{escape(description)}</small></a>'
        )
        if len(reading_cards) == 3:
            break
    reading_path_html = (
        '<div class="editorial-reading-path" data-analytics-section="thinking-editorial-reading">'
        '<div class="cms-listing-head"><p class="eyebrow">Start here · Three perspectives</p>'
        '<p>Selected examples of how I approach accountability, investment and adoption.</p></div>'
        '<div class="editorial-reading-grid">' + ''.join(reading_cards) + '</div></div>'
        if reading_cards else ""
    )

    section = (
        '<section class="section white cms-latest" id="thinking-articles"><div class="container" id="articles-catalog">'
        '<div class="head"><div><p class="eyebrow">Selected writing</p>'
        '<h2>Articles I believe are worth your time.</h2></div>'
        '<p>I wrote these pieces to examine the real decisions behind enterprise AI and data. '
        'They offer practical perspectives on strategy, governance, adoption and business value'
        '—and questions you can bring into your own work.</p>'
        '</div>' + highlight_html + reading_path_html
        + '<div class="cms-listing-head"><p class="eyebrow">All articles</p>'
        '<p>Browse the full collection, six at a time.</p></div>'
        + '<div class="recent-grid">' + ''.join(cards) + '</div>'
        + pagination + '</div></section>'
        '<style>'
        # The six-item catalogue must never allow covers to stretch CSS grid tracks.
        # Oversized cover images previously squeezed the adjacent text column.
        '.cms-latest .recent-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;align-items:stretch}'
        '.cms-latest .recent-grid>.cms-article-card{box-sizing:border-box;display:flex;flex-direction:column;'
        'width:100%;min-width:0;max-width:100%;min-height:0;padding:0;overflow:hidden;'
        'border:1px solid var(--line);background:var(--white);text-decoration:none!important}'
        '.cms-latest .cms-article-card>.cms-thinking-thumb{position:relative;display:block;flex:0 0 auto;'
        'width:100%!important;max-width:100%!important;height:auto!important;min-height:0!important;'
        'margin:0!important;aspect-ratio:16/9!important;overflow:hidden;background:#0b1220;border:0}'
        '.cms-latest .cms-article-card>.cms-thinking-thumb img{position:absolute;inset:0;display:block!important;'
        'width:100%!important;max-width:100%!important;height:100%!important;'
        'object-fit:contain!important;object-position:center center!important}'
        '.cms-latest .cms-article-card>.cms-fallback-cover{min-height:0!important}'
        '.cms-latest .cms-article-card-body{box-sizing:border-box;display:flex;flex:1 1 auto;'
        'flex-direction:column;min-width:0;width:100%;padding:22px 24px 23px}'
        '.cms-latest .cms-article-card-body h3{margin:14px 0 12px;'
        'font:500 clamp(23px,2.1vw,29px)/1.16 Georgia,serif;letter-spacing:-.02em;'
        'text-wrap:balance;overflow-wrap:break-word}'
        '.cms-latest .cms-article-card-body .cms-article-excerpt{display:-webkit-box;'
        '-webkit-box-orient:vertical;-webkit-line-clamp:3;overflow:hidden;'
        'margin:0;color:var(--muted);font-size:13px;line-height:1.65}'
        '.cms-latest .cms-article-card-body .read{margin-top:auto;padding-top:22px;line-height:1.5}'
        '@media(max-width:760px){.cms-latest .recent-grid{grid-template-columns:minmax(0,1fr);gap:16px}'
        '.cms-latest .cms-article-card-body{padding:20px 21px 22px}}'
        '.editorial-reading-path{margin:0 0 40px}.editorial-reading-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:18px}'
        '.editorial-reading-card{display:flex;flex-direction:column;gap:11px;padding:22px 20px;border:1px solid #d8d1c6;background:#fff;text-decoration:none!important;min-width:0}'
        '.editorial-reading-card:hover,.editorial-reading-card:focus-visible{border-color:#bd8460;background:#faf7f2}'
        '.editorial-reading-card span{font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:#995b39;font-weight:800}'
        '.editorial-reading-card strong{font:500 clamp(18px,2vw,23px)/1.23 Georgia,serif;color:#182333}'
        '.editorial-reading-card small{font-size:12px;line-height:1.55;color:#576071}'
        '@media(max-width:700px){.editorial-reading-grid{grid-template-columns:1fr}.editorial-reading-card{padding:20px}}'
        '.cms-thinking-thumb{margin:-25px -25px 20px;min-width:0;max-width:100%;box-sizing:border-box;aspect-ratio:2/1!important;overflow:hidden;'
        'background:#0b1220;display:flex;align-items:center;justify-content:center}.cms-thinking-thumb img{'
        'width:100%!important;max-width:100%!important;height:100%!important;display:block!important;object-fit:contain!important;'
        'object-position:center center!important}.cms-featured-thinking{min-width:0;max-width:100%;overflow:hidden;min-height:0!important}.cms-featured-thinking>*{min-width:0;max-width:100%}.cms-featured-thinking '
        '.cms-thinking-thumb{margin:0!important;aspect-ratio:2/1!important;width:100%!important;max-width:100%!important}.cms-featured-thinking '
        '.cms-fallback-cover{min-height:0!important;aspect-ratio:2/1!important}.cms-featured-thinking .cms-fallback-cover .cms-cover-copy{'
        'left:5%;top:9%;width:58%;max-width:58%}.cms-featured-thinking .cms-fallback-cover .cms-cover-copy span{margin-bottom:14px;font-size:8px}.cms-featured-thinking '
        '.cms-fallback-cover .cms-cover-copy strong{font-size:clamp(20px,3vw,34px)!important;line-height:1.04}.cms-featured-thinking .cms-fallback-cover .cms-cover-copy p{display:none}'
        '@media(min-width:1020px){.cms-featured-thinking{display:grid!important;grid-template-columns:minmax(0,.85fr) '
        'minmax(0,1.15fr)!important;grid-template-rows:auto auto auto auto auto;column-gap:34px;row-gap:0;align-items:start;'
        'padding:30px!important}.cms-featured-thinking .cms-thinking-thumb{grid-column:1;grid-row:1/6;align-self:center;'
        'max-height:none!important}.cms-featured-thinking>.kicker,.cms-featured-thinking>h2,.cms-featured-thinking>p,'
        '.cms-featured-thinking>.read-live,.cms-featured-thinking>.meta{grid-column:2}.cms-featured-thinking>h2{'
        'margin:12px 0 14px!important;font-size:clamp(30px,4vw,48px)!important}.cms-featured-thinking>.read-live{'
        'margin-top:16px!important}.cms-featured-thinking>.meta{margin-top:18px!important;padding-top:0!important}}'
        '@media(max-width:1019px){.cms-featured-thinking{display:flex!important;flex-direction:column!important}.cms-featured-thinking .cms-thinking-thumb{'
        'margin:0 0 22px!important;aspect-ratio:2/1!important;width:100%!important}.cms-featured-thinking>h2{font-size:clamp(34px,6vw,50px)!important}}'
        '@media(max-width:699px){.cms-featured-thinking{padding:20px!important}.cms-featured-thinking .cms-thinking-thumb{margin:0 0 18px!important}.cms-featured-thinking '
        '.cms-fallback-cover .cms-cover-copy{left:5%;top:10%;width:45%;max-width:45%}.cms-featured-thinking .cms-fallback-cover .cms-cover-copy span{'
        'margin:0;font-size:7px}.cms-featured-thinking .cms-fallback-cover .cms-cover-copy strong,.cms-featured-thinking .cms-fallback-cover .cms-cover-copy p{display:none}'
        '.cms-featured-thinking .cms-fallback-cover .cms-cover-network{opacity:.65;width:46%;height:76%;right:4%;bottom:12%}.cms-featured-thinking>h2{'
        'font-size:clamp(30px,8vw,42px)!important;margin:18px 0 14px!important}}'
        '.cms-thinking-highlight{max-width:100%;margin:0 0 42px}'
        '.cms-thinking-highlight .home-featured-story{max-width:100%;width:100%}'
        '.cms-thinking-highlight .home-featured-copy h3{margin:0;font:500 clamp(27px,2.8vw,38px)/1.14 Georgia,serif;'
        'letter-spacing:-.025em;overflow-wrap:anywhere;text-wrap:balance}'
        '.cms-thinking-highlight .home-featured-copy h3 a{text-decoration:none!important;color:#fff!important}'
        '.cms-thinking-highlight .home-featured-copy h3 a:hover{text-decoration:underline!important}'
        '.cms-listing-head{display:flex;align-items:baseline;justify-content:space-between;gap:12px;'
        'margin:0 0 18px;border-bottom:1px solid var(--line);padding-bottom:12px}'
        '.cms-listing-head>p{margin:0;color:var(--muted);font-size:12px}'
        '.cms-listing-head .eyebrow{color:var(--copper)}'
        '.cms-catalog-footer{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;'
        'gap:20px;margin-top:26px;padding-top:24px;border-top:1px solid var(--line)}'
        '.cms-catalog-footer>p{margin:0;color:var(--muted);font-size:12px;line-height:1.6}'
        '.cms-pagination{display:flex;align-items:center;flex-wrap:wrap;gap:8px}'
        '.cms-pagination a,.cms-pagination .catalog-page-current{display:inline-flex;align-items:center;'
        'justify-content:center;min-width:40px;min-height:40px;padding:9px 12px;'
        'border:1px solid var(--line);font-size:12px;font-weight:750;text-decoration:none!important;'
        'color:var(--ink)!important}'
        '.cms-pagination a:hover,.cms-pagination a:focus-visible{border-color:var(--copper);color:var(--copper)!important}'
        '.cms-pagination .catalog-page-current{background:var(--navy);border-color:var(--navy);color:#fff!important}'
        '.catalog-page-ellipsis{padding:8px;color:var(--muted)}'
        '@media(max-width:700px){.cms-listing-head{display:block}.cms-listing-head>p:last-child{margin-top:6px}'
        '.cms-thinking-highlight .home-featured-story{grid-template-columns:minmax(0,1fr)}'
        '.cms-thinking-highlight .home-featured-media{height:clamp(175px,45vw,240px)}'
        '.cms-thinking-highlight .home-featured-copy{padding:24px}'
        '.cms-thinking-highlight .home-featured-copy h3{font-size:clamp(26px,7vw,32px)}'
        '.cms-catalog-footer{align-items:flex-start;flex-direction:column}}'
        '</style>'
    )
    # Current templates have id="thinking-articles"; the former selector did
    # not include that attribute and incorrectly prepended the catalogue ahead
    # of the site navigation when no exact match was found.
    markers = (
        '<section class="section white" id="thinking-articles">',
        '<section class="section white"><div class="container"><div class="head"><div><p class="eyebrow">Selected writing</p>',
        '<section class="section white"><div class="container"><div class="head"><div><p class="eyebrow">More leadership questions</p>',
    )
    selected_marker = next((marker for marker in markers if marker in document), None)
    if selected_marker is not None:
        start = document.find(selected_marker)
        # Replace only the article section in the current template. Other
        # editorial collections (including Handbooks) are independent siblings.
        if selected_marker == markers[0]:
            depth = 0
            # The legacy article placeholder itself contains an upcoming
            # topics <section>. Stop at its outer closing tag, not the inner one.
            for tag in re.finditer(r"<section\b[^>]*>|</section\s*>", document[start:], re.I):
                if tag.group().startswith("</"):
                    depth -= 1
                    if depth == 0:
                        end = start + tag.end()
                        return CMS_FALLBACK_CSS + document[:start] + section + document[end:]
                else:
                    depth += 1
        end = document.find('<section class="section paper">', start + len(selected_marker))
        if end >= 0:
            return CMS_FALLBACK_CSS + document[:start] + section + document[end:]
        main_end = document.rfind("</main>")
        if main_end >= 0 and main_end > start:
            return CMS_FALLBACK_CSS + document[:start] + section + document[main_end:]
        return CMS_FALLBACK_CSS + document[:start] + section

    # Never put a fallback article catalogue ahead of the page's <nav>/<main>.
    if "</main>" in document:
        return CMS_FALLBACK_CSS + document.replace("</main>", section + "</main>", 1)
    return CMS_FALLBACK_CSS + document + section


def cms_share_document(article: CmsArticle) -> str:
    canonical = article_url(article)
    if article.legacy_key:
        image = f"{MEDIA_ORIGIN}/social/{article.slug}.png"
        image_type, image_width, image_height = "image/png", 1200, 627
    else:
        image, image_type, image_width, image_height = cms_feature_image_meta(article)
    description = article.meta_description or article.excerpt
    image_size_meta = (
        f'<meta property="og:image:type" content="{image_type}">'
        f'<meta property="og:image:width" content="{image_width}">'
        f'<meta property="og:image:height" content="{image_height}">'
        f'<meta property="og:image:alt" content="{escape(article.header_image_alt or article.title + " — Jair Ribeiro", quote=True)}">'
    )
    schema = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": article.title,
        "description": description,
        "datePublished": article.published_iso,
        "dateModified": (article.updated_at or article.published_at or article.published_iso)[:10],
        "mainEntityOfPage": {"@type": "WebPage", "@id": canonical},
        "image": [image],
        "author": {"@type": "Person", "name": "Jair Ribeiro", "url": BASE_URL},
        "publisher": {"@type": "Person", "name": "Jair Ribeiro", "url": BASE_URL},
        "articleSection": article.topic,
        "keywords": list(article.keywords),
    }
    # Python 3.11 f-string expressions cannot contain backslash escapes.
    schema_json = json.dumps(schema, ensure_ascii=False).replace("</", "<" + chr(92) + "/")
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(article.seo_title or article.title)}</title><meta name="description" content="{escape(description, quote=True)}"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{escape(canonical, quote=True)}"><link rel="image_src" href="{escape(image, quote=True)}"><meta property="og:type" content="article"><meta property="og:title" content="{escape(article.social_title or article.title, quote=True)}"><meta property="og:description" content="{escape(article.social_description or description, quote=True)}"><meta property="og:url" content="{escape(canonical, quote=True)}"><meta property="og:image" content="{escape(image, quote=True)}">{image_size_meta}<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{escape(article.social_title or article.title, quote=True)}"><meta name="twitter:description" content="{escape(article.social_description or description, quote=True)}"><meta name="twitter:image" content="{escape(image, quote=True)}"><meta property="article:published_time" content="{escape(article.published_iso, quote=True)}"><meta property="article:modified_time" content="{escape((article.updated_at or article.published_at or article.published_iso), quote=True)}"><script type="application/ld+json">{schema_json}</script></head><body><main><h1>{escape(article.title)}</h1><p>{escape(description)}</p><p><a href="{escape(article_relative_url(article), quote=True)}">{"Read the briefing preview" if article.kind == "Executive Briefing" else "Read the full article"}</a></p></main></body></html>'''


def inject_cms_article_metadata(article: CmsArticle) -> None:
    canonical = article_url(article)
    if article.legacy_key:
        image = f"{MEDIA_ORIGIN}/social/{article.slug}.png"
        image_type, image_width, image_height = "image/png", 1200, 627
    else:
        image, image_type, image_width, image_height = cms_feature_image_meta(article)
    description = article.meta_description or article.excerpt
    schema = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": article.title,
        "description": description,
        "datePublished": article.published_iso,
        "dateModified": article.updated_at or article.published_at or article.published_iso,
        "mainEntityOfPage": {"@type": "WebPage", "@id": canonical},
        "image": [image],
        "author": {"@type": "Person", "name": "Jair Ribeiro", "url": BASE_URL},
        "articleSection": article.topic,
        "keywords": list(article.keywords),
    }
    script = f'''
<script>
(() => {{
  const doc = window.parent.document;
  const title = {json.dumps(article.seo_title or article.title)};
  const description = {json.dumps(description)};
  const canonical = {json.dumps(canonical)};
  const image = {json.dumps(image)};
  doc.title = title;
  const setMeta = (selector, attr, key, value) => {{
    let el = doc.head.querySelector(selector);
    if (!el) {{ el = doc.createElement('meta'); el.setAttribute(attr, key); doc.head.appendChild(el); }}
    el.setAttribute('content', value || '');
  }};
  setMeta('meta[name="description"]','name','description',description);
  setMeta('meta[name="robots"]','name','robots','index,follow,max-image-preview:large');
  setMeta('meta[property="og:type"]','property','og:type','article');
  setMeta('meta[property="og:title"]','property','og:title',{json.dumps(article.social_title or article.title)});
  setMeta('meta[property="og:description"]','property','og:description',{json.dumps(article.social_description or description)});
  setMeta('meta[property="og:url"]','property','og:url',canonical);
  setMeta('meta[property="og:image"]','property','og:image',image);
  setMeta('meta[property="og:image:type"]','property','og:image:type',{json.dumps(image_type)});
  setMeta('meta[property="og:image:width"]','property','og:image:width',{json.dumps(str(image_width))});
  setMeta('meta[property="og:image:height"]','property','og:image:height',{json.dumps(str(image_height))});
  setMeta('meta[property="og:image:alt"]','property','og:image:alt',{json.dumps(article.header_image_alt or article.title + " — Jair Ribeiro")});
  setMeta('meta[name="twitter:card"]','name','twitter:card','summary_large_image');
  setMeta('meta[name="twitter:title"]','name','twitter:title',{json.dumps(article.social_title or article.title)});
  setMeta('meta[name="twitter:description"]','name','twitter:description',{json.dumps(article.social_description or description)});
  setMeta('meta[name="twitter:image"]','name','twitter:image',image);
  setMeta('meta[property="article:published_time"]','property','article:published_time',{json.dumps(article.published_at or article.published_iso)});
  setMeta('meta[property="article:modified_time"]','property','article:modified_time',{json.dumps(article.updated_at or article.published_at or article.published_iso)});
  let link = doc.head.querySelector('link[rel="canonical"]');
  if (!link) {{ link = doc.createElement('link'); link.setAttribute('rel','canonical'); doc.head.appendChild(link); }}
  link.setAttribute('href', canonical);
  let schema = doc.head.querySelector('script[data-jair-cms-article]');
  if (!schema) {{ schema = doc.createElement('script'); schema.type = 'application/ld+json'; schema.dataset.jairCmsArticle = 'true'; doc.head.appendChild(schema); }}
  schema.textContent = JSON.stringify({json.dumps(schema)});
}})();
</script>'''
    components.html(script, height=0, width=0)


def cms_sitemap_entries() -> list[tuple[str, str]]:
    return [(article_url(article), (article.updated_at or article.published_at or article.published_iso)[:10]) for article in fetch_published_articles()]

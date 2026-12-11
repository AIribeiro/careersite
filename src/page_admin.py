from __future__ import annotations

from dataclasses import replace
import base64
import html
import json
import os
import re

import streamlit as st
import streamlit.components.v1 as components

from briefing_infographic_admin import render_briefing_infographic_editor

from cms_header_generator import background_palette_for, configured_image_model, generate_templated_ai_header
from site_owner_persistence import (
    persistent_owner_session, show_owner_login_or_refresh, browser_owner_signout,
)

from site_cms import (
    OWNER_EMAIL,
    CmsArticle,
    admin_list_articles,
    article_preview_url,
    article_url,
    bundled_header_bytes,
    change_article_status,
    delete_article,
    delete_header_image,
    duplicate_article,
    # Session restored from verified same-site HttpOnly cookies.
    generate_metadata,
    normalize_header_image,
    premium_artwork_ready,
    premium_artwork_required,
    owner_signin,
    save_article,
    sanitize_article_html,
    slugify,
    strip_html,
    update_article_header_image,
    upload_header_image,
)
from premium_article_editorial import (
    is_editorial_format, needs_first_publication_review, premium_article_issues,
)

BRIEFING_REVIEW_CRITERIA = (
    "Decision and judgment: one clear business choice and defensible position.",
    "Substance: relevant exceptions, trade-offs, evidence and a next action.",
    "Sources: dated facts verified against primary authorities; limitations explicit.",
    "Originality: independent reasoning, no borrowed diagram or invented case.",
    "Visual quality: meaningful branded decision aid, mobile readability and accessibility.",
    "Publishing: independent reader, working references and contact action, plus contextual next-briefing links.",
)


def briefing_release_ready(kind: str, review_acknowledged: bool, infographic_ready: bool = False) -> bool:
    """Human sign-off gate for the Content Studio publish action.

    This does not claim automated source or visual verification.
    """
    return kind.strip().casefold() != "executive briefing" or (review_acknowledged and infographic_ready)


def _noindex() -> None:
    components.html(
        """
<script>
(() => {
  const doc = window.parent.document;
  let robots = doc.head.querySelector('meta[name="robots"]');
  if (!robots) {
    robots = doc.createElement('meta');
    robots.setAttribute('name', 'robots');
    doc.head.appendChild(robots);
  }
  robots.setAttribute('content', 'noindex,nofollow,noarchive');
  doc.title = 'Article CMS | Jair Ribeiro';
})();
</script>
""",
        height=0,
        width=0,
    )


def _css() -> None:
    st.markdown(
        """
<style>
.block-container{max-width:1420px;padding-top:1.4rem;padding-bottom:4rem}
[data-testid="stHeader"]{background:rgba(244,240,232,.92)}
.cms-hero{padding:22px 26px;margin:0 0 20px;border:1px solid #ddd4c7;background:linear-gradient(145deg,#fffdfa,#f1e9de)}
.cms-kicker{color:#c56f3d;font-size:.72rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase}
.cms-hero h1{margin:.3rem 0 .45rem;font:500 clamp(2rem,4vw,3.4rem)/1.02 Georgia,serif;color:#10131a}
.cms-hero p{max-width:850px;margin:0;color:#6f6a62;line-height:1.65}
.cms-card{padding:18px 20px;margin:0 0 12px;border:1px solid #ddd4c7;background:#fffdfa}
.cms-card h3{margin:.1rem 0 .45rem;font:500 1.35rem/1.18 Georgia,serif;color:#10131a}
.cms-card p{margin:.2rem 0;color:#6f6a62;font-size:.88rem}
.cms-status{display:inline-flex;padding:4px 8px;border:1px solid #ddd4c7;font-size:.68rem;font-weight:800;text-transform:uppercase;letter-spacing:.08em}
.cms-status-published{color:#315a43;border-color:#a7c3b1;background:#f2f8f4}
.cms-status-draft{color:#8b5c2f;border-color:#d9b38d;background:#fff7ef}
.cms-meta{font-size:.74rem;color:#777}
.cms-panel{padding:20px;border:1px solid #ddd4c7;background:#fffdfa}
.cms-panel-title{margin:0 0 14px;font:500 1.35rem/1.2 Georgia,serif}
.cms-help{font-size:.78rem;color:#6f6a62;line-height:1.55}
.cms-image{display:block;width:100%;max-height:420px;object-fit:cover;border:1px solid #ddd4c7;margin:8px 0 14px}
.cms-divider{height:1px;background:#ddd4c7;margin:20px 0}
.stButton>button,.stDownloadButton>button{border-radius:0!important}
[data-testid="stForm"]{border-radius:0!important}
</style>
""",
        unsafe_allow_html=True,
    )


def _session() -> dict | None:
    return persistent_owner_session()


def _login() -> None:
    st.markdown(
        f"""
<div class="cms-hero">
  <div class="cms-kicker">Private authoring</div>
  <h1>Portfolio article CMS</h1>
  <p>Owner access only. <strong>{html.escape(OWNER_EMAIL)}</strong> is pre-authorized; sign in with your password.</p>
</div>
""",
        unsafe_allow_html=True,
    )

    show_owner_login_or_refresh("admin")


def _split_csv(value: str) -> tuple[str, ...]:
    return tuple(item.strip() for item in re.split(r"[,\n]+", value or "") if item.strip())


def _inline_markup(value: str) -> str:
    safe = html.escape(value, quote=False)
    safe = re.sub(
        r"\[([^\]]+)\]\((https?://[^\s)]+)\)",
        r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>',
        safe,
    )
    safe = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", safe)
    safe = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", safe)
    return safe


def _plain_text_to_html(value: str) -> str:
    lines = (value or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    parts: list[str] = []
    paragraph: list[str] = []
    list_type: str | None = None
    list_items: list[str] = []

    def flush_paragraph() -> None:
        nonlocal paragraph
        if paragraph:
            text = " ".join(item.strip() for item in paragraph if item.strip())
            if text:
                parts.append(f"<p>{_inline_markup(text)}</p>")
            paragraph = []

    def flush_list() -> None:
        nonlocal list_type, list_items
        if list_type and list_items:
            items = "".join(f"<li>{_inline_markup(item)}</li>" for item in list_items)
            parts.append(f"<{list_type}>{items}</{list_type}>")
        list_type = None
        list_items = []

    for raw in lines:
        line = raw.strip()
        if not line:
            flush_paragraph()
            flush_list()
            continue

        if line in {"---", "***", "___"}:
            flush_paragraph()
            flush_list()
            parts.append("<hr>")
            continue

        heading = re.match(r"^(#{2,3})\s+(.+)$", line)
        if heading:
            flush_paragraph()
            flush_list()
            level = 2 if len(heading.group(1)) == 2 else 3
            parts.append(f"<h{level}>{_inline_markup(heading.group(2))}</h{level}>")
            continue

        quote = re.match(r"^>\s*(.+)$", line)
        if quote:
            flush_paragraph()
            flush_list()
            parts.append(f"<blockquote><p>{_inline_markup(quote.group(1))}</p></blockquote>")
            continue

        bullet = re.match(r"^[-*]\s+(.+)$", line)
        if bullet:
            flush_paragraph()
            if list_type not in {None, "ul"}:
                flush_list()
            list_type = "ul"
            list_items.append(bullet.group(1))
            continue

        ordered = re.match(r"^\d+[.)]\s+(.+)$", line)
        if ordered:
            flush_paragraph()
            if list_type not in {None, "ol"}:
                flush_list()
            list_type = "ol"
            list_items.append(ordered.group(1))
            continue

        flush_list()
        paragraph.append(line)

    flush_paragraph()
    flush_list()
    return "".join(parts)


def _editor_body_to_html(value: str) -> str:
    raw = (value or "").strip()
    if not raw:
        return ""
    if re.search(r"</?[a-z][^>]*>", raw, flags=re.I):
        return sanitize_article_html(raw)
    return sanitize_article_html(_plain_text_to_html(raw))


def _article_from_state(base: CmsArticle, prefix: str) -> CmsArticle:
    return replace(
        base,
        title=st.session_state.get(f"{prefix}_title", ""),
        subtitle=st.session_state.get(f"{prefix}_subtitle", ""),
        slug=st.session_state.get(f"{prefix}_slug", ""),
        content_html=_editor_body_to_html(st.session_state.get(f"{prefix}_body", "")),
        aside_html=sanitize_article_html(st.session_state.get(f"{prefix}_aside", "")),
        excerpt=st.session_state.get(f"{prefix}_excerpt", ""),
        header_image_url=st.session_state.get(f"{prefix}_image_url", ""),
        header_image_alt=st.session_state.get(f"{prefix}_image_alt", ""),
        seo_title=st.session_state.get(f"{prefix}_seo_title", ""),
        meta_description=st.session_state.get(f"{prefix}_meta_description", ""),
        keywords=_split_csv(st.session_state.get(f"{prefix}_keywords", "")),
        hashtags=_split_csv(st.session_state.get(f"{prefix}_hashtags", "")),
        category=st.session_state.get(f"{prefix}_category", ""),
        kind=st.session_state.get(f"{prefix}_kind", "Article"),
        source_url=st.session_state.get(f"{prefix}_source_url", ""),
        featured=bool(st.session_state.get(f"{prefix}_featured", False)),
        show_tags_publicly=bool(st.session_state.get(f"{prefix}_show_tags", False)),
        read_minutes=int(st.session_state.get(f"{prefix}_read_minutes", 1) or 1),
        social_title=st.session_state.get(f"{prefix}_social_title", ""),
        social_description=st.session_state.get(f"{prefix}_social_description", ""),
    )


EDITABLE_FIELDS = (
    "title", "slug", "subtitle", "content_html", "aside_html", "excerpt",
    "header_image_url", "header_image_alt", "seo_title", "meta_description",
    "keywords", "hashtags", "category", "kind", "source_url", "featured",
    "read_minutes", "social_title", "social_description", "show_tags_publicly",
)


def _article_dirty(base: CmsArticle, draft: CmsArticle) -> bool:
    return any(getattr(base, field) != getattr(draft, field) for field in EDITABLE_FIELDS)


def _leave_guard(dirty: bool) -> None:
    flag = "true" if dirty else "false"
    components.html(
        f"""
<script>
(() => {{
  const win = window.parent;
  if (win.__jairCmsBeforeUnload) {{
    win.removeEventListener('beforeunload', win.__jairCmsBeforeUnload);
    win.__jairCmsBeforeUnload = null;
  }}
  if ({flag}) {{
    const handler = (event) => {{
      event.preventDefault();
      event.returnValue = '';
      return '';
    }};
    win.__jairCmsBeforeUnload = handler;
    win.addEventListener('beforeunload', handler);
  }}
}})();
</script>
""",
        height=0,
        width=0,
    )


def _editor_back_control(article: CmsArticle, prefix: str) -> bool:
    draft = _article_from_state(article, prefix)
    dirty = _article_dirty(article, draft)
    if st.button("← Back to articles", key=f"{prefix}_back"):
        if dirty:
            st.session_state[f"{prefix}_confirm_leave"] = True
        else:
            st.session_state.pop("cms_edit_id", None)
            st.rerun()

    if st.session_state.get(f"{prefix}_confirm_leave"):
        st.warning("You have unsaved changes. Discard them and return to the article list?")
        discard, stay = st.columns(2)
        if discard.button("Discard changes", key=f"{prefix}_discard", use_container_width=True):
            for key in list(st.session_state):
                if key.startswith(f"{prefix}_"):
                    st.session_state.pop(key, None)
            st.session_state.pop("cms_edit_id", None)
            st.rerun()
        if stay.button("Keep editing", key=f"{prefix}_stay", use_container_width=True):
            st.session_state.pop(f"{prefix}_confirm_leave", None)
            st.rerun()
    return dirty


def _load_editor_state(article: CmsArticle, prefix: str) -> None:
    values = {
        "title": article.title,
        "subtitle": article.subtitle,
        "slug": article.slug,
        "body": article.content_html,
        "aside": article.aside_html,
        "excerpt": article.excerpt,
        "image_url": article.header_image_url,
        "image_alt": article.header_image_alt,
        "seo_title": article.seo_title,
        "meta_description": article.meta_description,
        "keywords": ", ".join(article.keywords),
        "hashtags": ", ".join(article.hashtags),
        "category": article.category,
        "kind": article.kind,
        "source_url": article.source_url,
        "featured": article.featured,
        "show_tags": article.show_tags_publicly,
        "read_minutes": article.read_minutes,
        "social_title": article.social_title,
        "social_description": article.social_description,
    }
    for name, value in values.items():
        key = f"{prefix}_{name}"
        if key not in st.session_state:
            st.session_state[key] = value


def _metadata(article: CmsArticle, prefix: str, force: bool = False) -> None:
    generated = generate_metadata(
        st.session_state.get(f"{prefix}_title", article.title),
        _editor_body_to_html(st.session_state.get(f"{prefix}_body", article.content_html)),
        st.session_state.get(f"{prefix}_subtitle", article.subtitle),
        bool(st.session_state.get(f"{prefix}_image_url", article.header_image_url)),
    )
    mappings = {
        "slug": "slug",
        "seo_title": "seo_title",
        "meta_description": "meta_description",
        "excerpt": "excerpt",
        "category": "category",
        "social_title": "social_title",
        "social_description": "social_description",
        "header_image_alt": "image_alt",
        "read_minutes": "read_minutes",
    }
    for source, target in mappings.items():
        key = f"{prefix}_{target}"
        # The Premium preview excerpt is purposeful editorial text, not a
        # disposable SEO field. Metadata regeneration must not overwrite it.
        if (source == "excerpt" and is_editorial_format(
            st.session_state.get(f"{prefix}_kind", article.kind)
        ) and st.session_state.get(key)):
            continue
        if force or not st.session_state.get(key):
            st.session_state[key] = generated[source]
    if force or not st.session_state.get(f"{prefix}_keywords"):
        st.session_state[f"{prefix}_keywords"] = ", ".join(generated["keywords"])
    if force or not st.session_state.get(f"{prefix}_hashtags"):
        st.session_state[f"{prefix}_hashtags"] = ", ".join(generated["hashtags"])


def _copy_button(label: str, text: str, key: str) -> None:
    safe = json.dumps(text)
    components.html(
        f"""
<button id="{key}" style="padding:9px 12px;border:1px solid #b9afa2;background:#fffdfa;cursor:pointer;font:700 12px system-ui">{html.escape(label)}</button>
<script>
document.getElementById({json.dumps(key)}).addEventListener('click', async () => {{
  try {{ await navigator.clipboard.writeText({safe}); }} catch (_) {{}}
}});
</script>
""",
        height=42,
    )


def _preview_document(
    article: CmsArticle, header_bytes: bytes | None = None,
    *, audience: str = "full",
) -> str:
    """Build a standalone Article preview for an explicit audience."""
    from site_cms import render_cms_article
    from site_image_styles import IMAGE_CSS
    from site_styles import CSS

    preview_article = article
    if header_bytes:
        preview_src = "data:image/webp;base64," + base64.b64encode(header_bytes).decode("ascii")
        preview_article = replace(article, header_image_url=preview_src)

    if is_editorial_format(preview_article.kind) and audience == "public":
        from article_reader_preview import render_public_article_preview
        rendered = render_public_article_preview(preview_article, preview_article.read_label)
    elif is_editorial_format(preview_article.kind):
        # The draft status shows the complete edition independent of the
        # owner's active reader session or the production release catalogue.
        rendered = render_cms_article(replace(preview_article, status="draft"))
    else:
        rendered = render_cms_article(preview_article)

    from editorial_newsletter_footer import append_newsletter_footer
    rendered = append_newsletter_footer(rendered)

    return (
        '<!doctype html><html lang="en"><head>'
        '<meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        + CSS
        + IMAGE_CSS
        + '<style>'
        'html,body{margin:0!important;padding:0!important;background:#f4f0e8!important;overflow-x:hidden}'
        'body{min-width:0}.site{width:100%;min-width:0}'
        '.nav{position:relative!important}'
        '</style></head><body><div class="site">'
        + rendered
        + '</div><script>window.scrollTo(0,0);</script></body></html>'
    )


def _preview(article: CmsArticle, header_bytes: bytes | None = None) -> None:
    if not article.title or not strip_html(article.content_html):
        st.warning("Add a title and article body before previewing.")
        return

    with st.expander("Reader experience · Preview before publishing", expanded=True):
        if is_editorial_format(article.kind):
            st.caption(
                "Check the real automatically extracted public introduction, then "
                "inspect the complete edition. Both reflect unsaved editor changes."
            )
            public_tab, full_tab = st.tabs([
                "Public introduction · No sign-in",
                "Complete article · Premium Reader",
            ])
            with public_tab:
                st.components.v1.html(
                    _preview_document(article, header_bytes, audience="public"),
                    height=1000, scrolling=True,
                )
            with full_tab:
                st.components.v1.html(
                    _preview_document(article, header_bytes, audience="full"),
                    height=1100, scrolling=True,
                )
        else:
            st.caption("Live preview of the current editor state.")
            st.components.v1.html(
                _preview_document(article, header_bytes),
                height=1100, scrolling=True,
            )


def _editor(article: CmsArticle, access_token: str) -> None:
    prefix = f"cms_{article.id or 'new'}"
    _load_editor_state(article, prefix)
    _editor_back_control(article, prefix)
    editorial_format = is_editorial_format(
        st.session_state.get(f"{prefix}_kind", article.kind)
    )

    left, right = st.columns([1.55, .75], gap="large")
    with left:
        st.markdown('<div class="cms-kicker">Article editor</div>', unsafe_allow_html=True)
        st.text_input("Title", key=f"{prefix}_title")
        st.text_area("Subtitle / deck", key=f"{prefix}_subtitle", height=80)

        if editorial_format:
            st.markdown("#### Public executive introduction")
            st.caption(
                "This executive summary appears to everyone before sign-in. "
                "Give readers a credible argument, not a promotional teaser. "
                "The introduction continues in the first paragraphs of the article below."
            )
            st.text_area(
                "Executive summary · Public", key=f"{prefix}_excerpt", height=155,
                placeholder="State the leadership problem, your judgment and why it matters…",
            )
            st.caption(
                "The public page automatically combines this summary with a "
                "bounded portion of the article's opening paragraphs and "
                "the actual section headings. There is no separate preview HTML field."
            )
            st.markdown("#### Complete article · Premium Reader")
            st.caption(
                "Write the public-facing opening first, then develop the deeper "
                "evidence, trade-offs, decisions and conclusion. The full manuscript "
                "is also readable without sign-in after its normal release period."
            )

        st.caption(
            "Paste plain text, lightweight Markdown, or safe HTML. "
            "Formatting: ## heading, ### subheading, **bold**, *italic*, "
            "> quote, - bullets, 1. numbered items, [text](https://link), and --- divider."
        )
        st.text_area(
            "Article body · Public opening followed by full analysis" if editorial_format else "Article body",
            key=f"{prefix}_body",
            height=540,
            placeholder="Paste or write the complete article here…",
        )

        st.markdown("#### Header image")
        st.caption(
            "AI header generation uses the article title, subtitle, category and excerpt to create "
            "a topic-specific motif, then applies the same Leading in the AI Enterprise template used by the current series."
        )
        current_image = st.session_state.get(f"{prefix}_image_url", "")
        palette_seed = (
            st.session_state.get(f"{prefix}_slug", "").strip()
            or slugify(st.session_state.get(f"{prefix}_title", ""))
            or "untitled"
        )
        palette = background_palette_for(palette_seed)
        st.caption(
            f"Background palette: {palette['name']} · pseudo-random but stable for this article. "
            "Different article identities produce different palette variants."
        )

        st.caption(
            f"Image route: OpenRouter · {configured_image_model()} · ZDR required · data collection denied."
        )

        def _openrouter_key() -> str:
            env_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
            if env_key:
                return env_key
            try:
                return str(st.secrets["OPENROUTER_API_KEY"]).strip()
            except Exception:
                return ""

        ai_label = "Regenerate AI header" if current_image else "Generate AI header"
        if st.button(ai_label, key=f"{prefix}_generate_header", use_container_width=True):
            key = _openrouter_key()
            if not key:
                st.error(
                    "AI header generation is not configured yet. Add OPENROUTER_API_KEY to the Streamlit app secrets."
                )
            elif not st.session_state.get(f"{prefix}_title", "").strip():
                st.warning("Add the article title before generating a header.")
            else:
                try:
                    with st.spinner("Generating the AI motif and applying the article-header template…"):
                        generated = generate_templated_ai_header(
                            key,
                            title=st.session_state.get(f"{prefix}_title", ""),
                            subtitle=st.session_state.get(f"{prefix}_subtitle", ""),
                            category=st.session_state.get(f"{prefix}_category", ""),
                            excerpt=st.session_state.get(f"{prefix}_excerpt", ""),
                            palette_seed=palette_seed,
                        )
                        new_url = upload_header_image(
                            access_token,
                            st.session_state.get(f"{prefix}_slug")
                            or st.session_state.get(f"{prefix}_title"),
                            "ai-generated-header.webp",
                            "image/webp",
                            generated,
                        )
                    old_url = st.session_state.get(f"{prefix}_image_url", "")
                    image_alt = st.session_state.get(f"{prefix}_image_alt", "").strip()
                    if not image_alt:
                        image_alt = f"Editorial illustration for {st.session_state.get(f'{prefix}_title', '').strip()}"
                        st.session_state[f"{prefix}_image_alt"] = image_alt

                    if article.id:
                        update_article_header_image(access_token, article.id, new_url, image_alt)

                    st.session_state[f"{prefix}_image_url"] = new_url
                    st.session_state[f"{prefix}_image_preview_bytes"] = normalize_header_image(
                        generated, "image/webp"
                    )
                    if old_url and old_url != new_url:
                        delete_header_image(access_token, old_url)
                    st.success("AI header generated, saved and refreshed across the article and thumbnail.")
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))
        upload = st.file_uploader(
            "Upload / replace header image",
            type=["jpg", "jpeg", "png", "webp", "avif"],
            key=f"{prefix}_upload",
            help="Images are automatically normalized to the portfolio 2:1 header format (1600×800) without cropping the source content.",
        )

        normalized_upload: bytes | None = None
        if upload is not None:
            try:
                normalized_upload = normalize_header_image(
                    upload.getvalue(),
                    upload.type or "application/octet-stream",
                )
                st.caption("New header preview · adapted to 1600×800")
                st.image(normalized_upload, use_container_width=True)
            except Exception as exc:
                st.error(f"Image preview failed: {exc}")
        else:
            preview_bytes = st.session_state.get(f"{prefix}_image_preview_bytes")
            if preview_bytes:
                st.caption("Current header")
                st.image(preview_bytes, use_container_width=True)
            elif current_image:
                bundled = bundled_header_bytes(article.slug)
                if "/cms-header/" in current_image and bundled is not None:
                    st.caption("Current header")
                    st.image(bundled, use_container_width=True)
                else:
                    st.caption("Current header")
                    st.image(current_image, use_container_width=True)

        upcol, rmcol = st.columns(2)
        if upload is not None and normalized_upload is not None and upcol.button(
            "Upload image", key=f"{prefix}_upload_btn"
        ):
            try:
                new_url = upload_header_image(
                    access_token,
                    st.session_state.get(f"{prefix}_slug") or st.session_state.get(f"{prefix}_title"),
                    "normalized-header.webp",
                    "image/webp",
                    normalized_upload,
                )
                old_url = st.session_state.get(f"{prefix}_image_url", "")
                image_alt = st.session_state.get(f"{prefix}_image_alt", "").strip()
                if not image_alt:
                    image_alt = st.session_state.get(f"{prefix}_title", "").strip()
                    st.session_state[f"{prefix}_image_alt"] = image_alt

                if article.id:
                    update_article_header_image(access_token, article.id, new_url, image_alt)

                st.session_state[f"{prefix}_image_url"] = new_url
                st.session_state[f"{prefix}_image_preview_bytes"] = normalized_upload
                if old_url and old_url != new_url:
                    delete_header_image(access_token, old_url)
                st.success("Header image saved. Article header and Thinking thumbnail now use the new image.")
                st.rerun()
            except Exception as exc:
                st.error(str(exc))
        if current_image and rmcol.button("Remove image", key=f"{prefix}_remove_image"):
            try:
                if article.id:
                    update_article_header_image(access_token, article.id, "")
                delete_header_image(access_token, current_image)
                st.session_state[f"{prefix}_image_url"] = ""
                st.session_state.pop(f"{prefix}_image_preview_bytes", None)
                st.success("Header image removed.")
                st.rerun()
            except Exception as exc:
                st.error(str(exc))

    body_text = strip_html(_editor_body_to_html(st.session_state.get(f"{prefix}_body", "")))
    if (
        st.session_state.get(f"{prefix}_title", "").strip()
        and len(body_text) >= 80
        and not st.session_state.get(f"{prefix}_metadata_seeded", False)
    ):
        _metadata(article, prefix, force=False)
        st.session_state[f"{prefix}_metadata_seeded"] = True

    with right:
        st.markdown('<div class="cms-kicker">Publishing</div>', unsafe_allow_html=True)
        if st.button("Generate / regenerate metadata", use_container_width=True, key=f"{prefix}_generate"):
            _metadata(article, prefix, force=True)
            st.success("Metadata regenerated. Every field remains editable.")
            st.rerun()

        st.text_input("Slug", key=f"{prefix}_slug")
        st.text_input("Category / topic", key=f"{prefix}_category")
        st.selectbox(
            "Format",
            ["Article", "Executive Briefing", "Point of view", "Field note", "Decision note", "Framework"],
            key=f"{prefix}_kind",
        )
        if st.session_state.get(f"{prefix}_kind", "").strip().casefold() == "executive briefing":
            with st.expander("Executive briefing · editorial quality standard", expanded=True):
                st.caption(
                    "Reference: EU AI Act — What Executives Must Decide Now. "
                    "Treat its depth, source discipline, original visual explanation and decision "
                    "usefulness as the benchmark. Do not copy its content or design."
                )
                for criterion in BRIEFING_REVIEW_CRITERIA:
                    st.markdown(f"- {criterion}")
                st.caption(
                    "Full editorial contract: docs/executive_briefings_editorial_standard.md "
                    "(portfolio GitHub repository). The review below is a human acknowledgement, "
                    "not automated fact checking or a claim that the deployed page was inspected."
                )
        if not editorial_format:
            st.text_area("Excerpt", key=f"{prefix}_excerpt", height=120)
        else:
            st.caption(
                "Public summary is managed beside the manuscript; regenerating "
                "SEO metadata will preserve your approved executive wording."
            )
        st.text_input("SEO title", key=f"{prefix}_seo_title")
        st.text_area("Meta description", key=f"{prefix}_meta_description", height=100)
        st.text_input("Keywords", key=f"{prefix}_keywords", help="Comma-separated")
        st.text_input("Hashtags", key=f"{prefix}_hashtags", help="Comma-separated")
        st.text_input("Image alt text", key=f"{prefix}_image_alt")
        st.number_input("Read time (minutes)", min_value=1, max_value=120, step=1, key=f"{prefix}_read_minutes")
        st.text_input("Social title", key=f"{prefix}_social_title")
        st.text_area("Social description", key=f"{prefix}_social_description", height=90)
        st.text_input("Original / source URL (optional)", key=f"{prefix}_source_url")
        st.caption("Highlight is automatic: each new article leads for 24 hours; after that, the most-read published article is highlighted. Weekly AI is separate.")
        st.checkbox("Show hashtags publicly", key=f"{prefix}_show_tags")

        with st.expander("Advanced article aside"):
            st.text_area("Aside HTML", key=f"{prefix}_aside", height=160)

        draft = _article_from_state(article, prefix)
        article_issues = premium_article_issues(draft) if editorial_format else ()
        if editorial_format:
            with st.expander("Premium Article · Editorial release check", expanded=True):
                st.caption(
                    "The public introduction must be useful on its own; "
                    "the complete article must provide the evidence and decisions. "
                    "These checks apply to first publication, not revisions of existing work."
                )
                if article_issues:
                    for issue in article_issues:
                        st.warning(issue)
                else:
                    st.success("Executive summary and opening meet the CMS structural checks.")
                st.caption(
                    "Use Preview to inspect the exact anonymous opening and the "
                    "complete registered-reader edition. Structural checks do not "
                    "substitute for source verification or editorial review."
                )
        infographic_ready = render_briefing_infographic_editor(article, draft, access_token, prefix)
        premium_ready = premium_artwork_ready(draft)
        if premium_artwork_required(draft):
            if premium_ready:
                st.caption("Premium infographic package verified: desktop/mobile images and A4 PDF match the article.")
            else:
                st.warning(
                    "A source-matched premium infographic bundle is required before publishing "
                    "this new Executive Briefing. Save the approved desktop/mobile artwork and "
                    "A4 PDF using scripts/build_briefing_artwork_bundle.py, then complete "
                    "the CMS infographic review. See docs/executive_briefings_premium_visual_release.md."
                )
        review_acknowledged = False
        if draft.kind.strip().casefold() == "executive briefing":
            review_acknowledged = st.checkbox(
                "I have reviewed this briefing against all six editorial release criteria.",
                key=f"{prefix}_briefing_release_reviewed",
                help=(
                    "Verify content, primary sources, original explanatory visuals, "
                    "mobile readability, publication links and the decision record. "
                    "A checked box is human sign-off, not an automated validation."
                ),
            )
            if not review_acknowledged:
                st.caption("Complete the editorial review and approve the infographic before publishing. Draft saving remains available.")

        pub_label = "Update published article" if article.status == "published" else "Publish"
        save_col, pub_col = st.columns(2)
        if save_col.button("Save draft", use_container_width=True, key=f"{prefix}_save"):
            try:
                saved = save_article(access_token, replace(draft, status="draft"))
                st.session_state["cms_edit_id"] = saved.id
                st.success("Draft saved.")
                st.rerun()
            except Exception as exc:
                st.error(str(exc))
        if pub_col.button(
            pub_label, type="primary", use_container_width=True,
            key=f"{prefix}_publish",
            disabled=(not briefing_release_ready(draft.kind, review_acknowledged, infographic_ready)
                      or not premium_ready
                      or (needs_first_publication_review(draft) and bool(article_issues))),
        ):
            try:
                saved = save_article(access_token, replace(draft, status="published"))
                st.session_state["cms_edit_id"] = saved.id
                if article.status == "published":
                    st.success("Published article updated. Internal portfolio links refreshed.")
                else:
                    st.success("Article published. Internal portfolio links added.")
                st.rerun()
            except Exception as exc:
                st.error(str(exc))

        action1, action2, action3 = st.columns(3)
        if action1.button("Preview", use_container_width=True, key=f"{prefix}_preview"):
            st.session_state[f"{prefix}_show_preview"] = True
        if article.id and article.status == "published" and action2.button(
            "Unpublish",
            use_container_width=True,
            key=f"{prefix}_unpublish",
        ):
            try:
                change_article_status(access_token, article.id, "draft")
                st.success("Article unpublished.")
                st.rerun()
            except Exception as exc:
                st.error(str(exc))
        if article.id and action3.button(
            "Delete article",
            use_container_width=True,
            key=f"{prefix}_delete",
        ):
            st.session_state["cms_delete_id"] = article.id

        if article.id and st.session_state.get("cms_delete_id") == article.id:
            st.warning(f'Delete “{article.title}”? This cannot be undone.')
            delete_yes, delete_no = st.columns(2)
            if delete_yes.button(
                "Confirm delete",
                type="primary",
                use_container_width=True,
                key=f"{prefix}_confirm_delete",
            ):
                try:
                    delete_header_image(access_token, article.header_image_url)
                    delete_article(access_token, article.id)
                    st.session_state.pop("cms_delete_id", None)
                    st.session_state.pop("cms_edit_id", None)
                    st.success("Article deleted.")
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))
            if delete_no.button(
                "Cancel",
                use_container_width=True,
                key=f"{prefix}_cancel_delete",
            ):
                st.session_state.pop("cms_delete_id", None)
                st.rerun()

        _copy_button("Copy hashtags", " ".join(draft.hashtags), f"{prefix}_copy_hash")
        _copy_button(
            "Copy metadata",
            json.dumps(
                {
                    "title": draft.seo_title,
                    "description": draft.meta_description,
                    "slug": slugify(draft.slug or draft.title),
                    "keywords": list(draft.keywords),
                    "hashtags": list(draft.hashtags),
                },
                ensure_ascii=False,
                indent=2,
            ),
            f"{prefix}_copy_meta",
        )

    final_draft = _article_from_state(article, prefix)
    _leave_guard(_article_dirty(article, final_draft))

    if st.session_state.get(f"{prefix}_show_preview"):
        preview_bytes = st.session_state.get(f"{prefix}_image_preview_bytes")
        if not preview_bytes and "/cms-header/" in final_draft.header_image_url:
            preview_bytes = bundled_header_bytes(final_draft.slug)
        _preview(final_draft, preview_bytes)


def _extract_legacy_article(article_meta, renderer) -> tuple[str, str]:
    rendered = renderer()
    body_match = re.search(
        r'<article class="article-body">(.*?)(?:<section class="article-share">|</article>)',
        rendered,
        flags=re.S,
    )
    if body_match:
        body = body_match.group(1).strip()
    else:
        note_match = re.search(r'<article class="note-full">(.*?)</article>', rendered, flags=re.S)
        body = note_match.group(1).strip() if note_match else ""
    aside_match = re.search(r'<aside class="article-aside">(.*?)</aside>', rendered, flags=re.S)
    aside = aside_match.group(1).strip() if aside_match else ""
    return sanitize_article_html(body), sanitize_article_html(aside)


def _import_existing(access_token: str, current: list[CmsArticle]) -> None:
    existing = {article.legacy_key for article in current if article.legacy_key}
    from page_thinking import ROUTES
    from thinking_articles import ARTICLES

    imported = 0
    for meta in ARTICLES:
        if meta.key in existing:
            continue
        renderer = ROUTES.get(meta.key)
        if renderer is None:
            continue
        body, aside = _extract_legacy_article(meta, renderer)
        if not strip_html(body):
            continue
        article = CmsArticle(
            title=meta.title,
            slug=meta.slug,
            subtitle=meta.standfirst,
            content_html=body,
            aside_html=aside,
            excerpt=meta.standfirst,
            seo_title=meta.seo_title,
            meta_description=meta.seo_description,
            keywords=tuple(meta.tags),
            hashtags=tuple("#" + re.sub(r"[^A-Za-z0-9]", "", tag) for tag in meta.tags),
            category=meta.topic,
            kind=meta.kind,
            status="published",
            featured=meta.key in {"stop_ai_use_case", "roi_diagnosed_too_late"},
            legacy_key=meta.key,
            read_minutes=meta.read_minutes,
            social_title=meta.social_title,
            social_description=meta.social_description,
            published_at=f"{meta.published_iso}T12:00:00+00:00",
        )
        save_article(access_token, article)
        imported += 1
    st.success(f"Imported {imported} existing portfolio article(s).")



_PRIVATE_VIEW_ROUTES = {
    "hiring": "Hiring overview",
    "stages": "Stages & MTO",
    "salary": "Salary Intelligence",
    "meetings": "Recruiter meetings",
    "followups": "Follow-up manager",
    "jobs": "Job search",
    "market": "Job market",
    "predictions": "Job predictions",
    "deep": "Detailed analysis",
}
_PRIVATE_ROUTE_KEYS = {label: key for key, label in _PRIVATE_VIEW_ROUTES.items()}


def _private_view_changed() -> None:
    selected = st.session_state.get("admin_private_analytics_view", "Hiring overview")
    route = _PRIVATE_ROUTE_KEYS.get(selected, "hiring")
    st.query_params["view"] = route
    st.query_params["workspace"] = "private"
    st.session_state["_owner_last_private_url"] = route


def _distribution_links(articles: list[CmsArticle]) -> None:
    """Owner-only canonical links for intentional portfolio distribution."""
    from site_campaign_links import CHANNEL_MEDIA, make_distribution_link
    from site_shortlinks import short_article_link

    with st.expander("Distribution links · source and campaign tracking", expanded=False):
        st.caption(
            "Use these links when publishing articles, WEEKLY AI, Daily Quotes "
            "or sending portfolio introductions. Existing untagged visits "
            "cannot be reconstructed from a link created today."
        )
        locations = {
            "Portfolio home": "https://jairribeiro-ai.streamlit.app/",
            "Thinking & articles": "https://jairribeiro-ai.streamlit.app/?page=thinking",
            "WEEKLY AI archive": "https://jairribeiro-ai.streamlit.app/?page=thinking&weekly_ai=archive",
            "Leadership impact": "https://jairribeiro-ai.streamlit.app/?page=impact",
            "AI governance": "https://jairribeiro-ai.streamlit.app/?page=governance",
        }
        for article in articles:
            if article.status.lower() == "published" and article.slug:
                locations[f"Article: {article.title}"] = article_url(article)
        col1, col2 = st.columns(2)
        with col1:
            channel = st.selectbox("Distribution channel", list(CHANNEL_MEDIA),
                                   key="cms_distribution_channel")
            campaign_choice = st.selectbox(
                "Campaign", ["portfolio", "thinking", "weekly_ai", "dailyquote",
                             "introduction", "outreach", "custom"],
                key="cms_distribution_campaign",
            )
        with col2:
            destination = st.selectbox("Destination", list(locations),
                                       key="cms_distribution_destination")
            custom = (st.text_input("Custom campaign slug",
                                    placeholder="weekly_ai_2026_w42",
                                    key="cms_distribution_custom")
                      if campaign_choice == "custom" else "")
        campaign = custom if campaign_choice == "custom" else campaign_choice
        slug = ""
        for article in articles:
            if destination == f"Article: {article.title}":
                slug = article.slug
                break
        if campaign:
            try:
                role = "article" if slug and campaign == "thinking" else ""
                link = make_distribution_link(
                    locations[destination], channel=channel,
                    campaign=campaign, content=slug, role=role,
                )
                compact = short_article_link(
                    slug, channel, campaign=campaign, role=role
                ) if slug else None
                if compact:
                    st.caption("Short link · permanent, first-party, channel-tagged")
                    st.code(compact, language=None, wrap_lines=False)
                    with st.expander("Full tracked destination", expanded=False):
                        st.code(link, language=None, wrap_lines=True)
                else:
                    st.code(link, language=None, wrap_lines=True)
                st.caption(
                    "Source and UTM tags identify the declared distribution channel; "
                    "campaign and content tags describe the publication. "
                    "Short links expand to the full native article URL before analytics records a visit."
                )
            except ValueError as exc:
                st.warning(str(exc))


def _dashboard(session: dict, workspace_mode: str | None = None) -> None:
    token = str(session["access_token"])
    user = session.get("user") or {}
    email_value = str(user.get("email") or OWNER_EMAIL)

    # In the unified four-workspace console the parent owns navigation,
    # context and sign-out. Keep the standalone legacy admin layout intact.
    if workspace_mode is None:
        top_a, top_b = st.columns([1, .28])
        with top_a:
            st.markdown(
                '<div class="cms-hero"><div class="cms-kicker">Private authoring</div>'
                '<h1>Owner workspace</h1>'
                '<p>Private reporting and portfolio publishing.</p></div>',
                unsafe_allow_html=True,
            )
        with top_b:
            st.caption(email_value)
            if st.button("Sign out", use_container_width=True):
                browser_owner_signout()
                return
    elif workspace_mode == "CMS":
        from page_owner_workspaces import _hero
        _hero(
            "Editorial operations", "Content Studio",
            "Draft, review, publish and maintain the portfolio's original articles. "
            "Tracked campaign links now live in Social Media Presence.",
        )

    # The legacy standalone Admin renderer still uses the original menu.
    # The unified Analytics page supplies a workspace mode and reuses all
    # existing private reports/CMS widgets without reimplementing them.
    if workspace_mode == "private":
        route = str(st.query_params.get("view", "hiring")).lower().strip()
        selected = _PRIVATE_VIEW_ROUTES.get(route, "Hiring overview")
        if (st.session_state.get("_owner_last_private_url") != route or
                "admin_private_analytics_view" not in st.session_state):
            st.session_state["admin_private_analytics_view"] = selected
            st.session_state["_owner_last_private_url"] = route
        workspace = st.segmented_control(
            "Private analytics view",
            options=list(_PRIVATE_ROUTE_KEYS),
            key="admin_private_analytics_view",
            on_change=_private_view_changed,
            width="stretch",
        ) or "Hiring overview"
        if workspace == "Detailed analysis":
            workspace = st.segmented_control(
                "Detailed analysis",
                options=[
                    "Detailed job analytics", "Stale applications",
                    "Rejection Analytics", "Hiring market",
                ],
                default="Detailed job analytics",
                key="admin_private_detail_view",
                width="stretch",
            ) or "Decision overview"
    elif workspace_mode == "CMS":
        workspace = "CMS"
    else:
        workspace = st.segmented_control(
            "Private owner workspace",
            options=["CMS","Follow-up manager","Recruiter meetings","Detailed job analytics","Stale applications","Rejection Analytics","Hiring market","Decision overview"],
            default="CMS",
            key="admin_private_workspace",
            width="stretch",
        )
    if workspace == "Follow-up manager":
        from page_followup_manager import render_followup_manager
        render_followup_manager(session)
        return
    if workspace == "Recruiter meetings":
        from page_recruiter_meetings import render_recruiter_meetings
        render_recruiter_meetings(session)
        return
    if workspace == "Hiring overview":
        from page_owner_workspaces import render_owner_hiring_home
        render_owner_hiring_home(session)
        return
    if workspace == "Stages & MTO":
        from page_owner_workspaces import render_owner_stage_dashboard
        render_owner_stage_dashboard(session)
        return
    if workspace == "Salary Intelligence":
        from page_salary_intelligence import render_salary_intelligence
        render_salary_intelligence(session)
        return
    if workspace == "Job search":
        from page_public_analytics import render_public_job_search
        render_public_job_search()
        return
    if workspace == "Job market":
        from page_public_analytics import render_public_swedish_market
        render_public_swedish_market()
        return
    if workspace == "Job predictions":
        from page_public_predictions import render_public_hiring_predictions
        render_public_hiring_predictions()
        return
    if workspace == "Detailed job analytics":
        from page_job_search_analytics import render_job_search_analytics
        render_job_search_analytics(session)
        return
    if workspace == "Stale applications":
        from page_stale_applications import render_private_staleness
        st.title("Stale applications · evidence review")
        render_private_staleness(token)
        return
    if workspace == "Rejection Analytics":
        from page_rejection_analytics import render_rejection_analytics
        render_rejection_analytics(session)
        return
    if workspace == "Hiring market":
        from page_job_market_insights import render_swedish_job_market
        render_swedish_job_market(session)
        return
    if workspace == "Decision overview":
        from page_analytics_overview import render_analytics_overview
        render_analytics_overview(session)
        return

    try:
        articles = admin_list_articles(token)
    except Exception as exc:
        st.error(str(exc))
        return

    # Campaign/source attribution and tracked links are managed in the
    # dedicated Social Media Presence workspace; do not duplicate controls.
    if not st.session_state.get("cms_edit_id"):
        summary = st.columns(3, gap="small")
        summary[0].metric("Published articles", sum(a.status.lower() == "published" for a in articles))
        summary[1].metric("Drafts in progress", sum(a.status.lower() == "draft" for a in articles))
        summary[2].metric("Total content records", len(articles))
        st.caption("Publishing and article lifecycle are managed here. "
                   "Distribution and source tracking are managed under Social Media Presence.")

    edit_id = st.session_state.get("cms_edit_id")
    if edit_id == "__new__":
        article = CmsArticle()
        _editor(article, token)
        return
    if edit_id:
        article = next((item for item in articles if item.id == edit_id), None)
        if article is None:
            st.session_state.pop("cms_edit_id", None)
            st.rerun()
        _editor(article, token)
        return

    controls = st.columns([.72, .28])
    with controls[0]:
        search = st.text_input("Search articles", placeholder="Title, category or slug")
    with controls[1]:
        status_filter = st.selectbox("Status", ["All", "Published", "Draft"])

    a, b = st.columns(2)
    if a.button("＋ New article", type="primary", use_container_width=True):
        st.session_state["cms_edit_id"] = "__new__"
        st.rerun()
    if b.button("Import existing portfolio articles", use_container_width=True):
        try:
            _import_existing(token, articles)
            st.rerun()
        except Exception as exc:
            st.error(str(exc))

    query = search.lower().strip()
    filtered = []
    for article in articles:
        if status_filter != "All" and article.status.lower() != status_filter.lower():
            continue
        haystack = f"{article.title} {article.slug} {article.category}".lower()
        if query and query not in haystack:
            continue
        filtered.append(article)

    if not filtered:
        st.info("No articles match the current filter.")
        return

    for article in filtered:
        badge = f'<span class="cms-status cms-status-{article.status}">{html.escape(article.status)}</span>'
        st.markdown(
            f"""
<div class="cms-card">
  {badge}
  <h3>{html.escape(article.title)}</h3>
  <p>{html.escape(article.category or "Uncategorized")} · {html.escape(article.slug)}</p>
  <div class="cms-meta">Updated {html.escape(article.updated_at[:16].replace("T", " ") if article.updated_at else "—")}{" · Auto-highlighted" if article.featured else ""}</div>
</div>
""",
            unsafe_allow_html=True,
        )
        cols = st.columns([1, 1, 1, 1, 1])
        if cols[0].button("Edit", key=f"edit_{article.id}", use_container_width=True):
            st.session_state["cms_edit_id"] = article.id
            st.rerun()
        if cols[1].button("Duplicate", key=f"dup_{article.id}", use_container_width=True):
            try:
                copy = duplicate_article(token, article)
                st.session_state["cms_edit_id"] = copy.id
                st.rerun()
            except Exception as exc:
                st.error(str(exc))
        if article.status == "published":
            if cols[2].button("Unpublish", key=f"status_{article.id}", use_container_width=True):
                change_article_status(token, article.id, "draft")
                st.rerun()
            cols[3].link_button("Open", article_preview_url(article), use_container_width=True)
        else:
            if article.kind.strip().casefold() == "executive briefing":
                if cols[2].button(
                    "Review to publish", key=f"status_{article.id}", use_container_width=True,
                    help="Executive AI Briefings require the six-point editorial review in the editor.",
                ):
                    st.session_state["cms_edit_id"] = article.id
                    st.rerun()
            elif cols[2].button("Publish", key=f"status_{article.id}", use_container_width=True):
                change_article_status(token, article.id, "published")
                st.rerun()
            cols[3].button("Open", disabled=True, key=f"open_{article.id}", use_container_width=True)

        if cols[4].button("Delete", key=f"delete_{article.id}", use_container_width=True):
            st.session_state["cms_delete_id"] = article.id

        if st.session_state.get("cms_delete_id") == article.id:
            st.warning(f'Delete “{article.title}”? This cannot be undone.')
            yes, no = st.columns(2)
            if yes.button("Confirm delete", type="primary", key=f"confirm_{article.id}", use_container_width=True):
                delete_header_image(token, article.header_image_url)
                delete_article(token, article.id)
                st.session_state.pop("cms_delete_id", None)
                st.rerun()
            if no.button("Cancel", key=f"cancel_{article.id}", use_container_width=True):
                st.session_state.pop("cms_delete_id", None)
                st.rerun()


def render_admin_dashboard() -> None:
    _noindex()
    _css()
    session = _session()
    if session is None:
        _login()
        return
    _dashboard(session)

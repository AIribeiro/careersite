from __future__ import annotations

import json
import streamlit.components.v1 as components

from site_assets import LINKEDIN, MEDIUM, EMAIL
from thinking_articles import ArticleMeta, article_social_image_url, article_url

# CI commits this canonical preview. Public page imports must never open,
# resize or write images merely to populate a social sharing meta tag.
SOCIAL_IMAGE = "https://jairribeiro-ai.streamlit.app/app/static/jair-ribeiro-social-preview.png"

# Keep the native Streamlit homepage consistent with the branded frame's
# public metadata. Individual publication pages retain their own SEO fields.
HOME_TITLE = "Jair Ribeiro | Enterprise AI & Data Leadership"
HOME_DESCRIPTION = (
    "Enterprise AI and Data leadership: AI strategy, portfolio decisions, "
    "technical delivery, governance and adoption, with AI experience "
    "dating to IBM Watson in 2016."
)
HOME_KEYWORDS = (
    "Jair Ribeiro, Enterprise AI, AI Strategy, AI Governance, AI Adoption, "
    "Responsible AI, Data Strategy, Data Governance, AI Leadership, "
    "Executive AI Briefings, AI Operating Models, AI Advisory"
)

DESCRIPTIONS = {
    "handbooks": "Explore five sector handbooks on AI in Sweden. Download the free 48-page Manufacturing & Automotive PDF with investment examples and a fillable decision sheet.",
    "work-value-demo": "Explore a complete synthetic multi-brand rental vehicle turnaround assessment, change work allocation, quality and investment assumptions, and see the decision respond. Public AI Decision Studio case lab.",
    "home": HOME_DESCRIPTION,
    "impact": "Enterprise AI leadership in practice: GenAI prototypes, portfolio assessment, distributed governance, 100+ AI learning sessions and shared analytics capacity.",
    "newsletter": "Subscribe to Thinking by Jair Ribeiro: articles, Executive AI Briefings, Weekly AI and subscriber-only editorial perspectives for enterprise leaders.",
    "thinking": "Articles by Jair Ribeiro on enterprise AI and data leadership, governance, adoption, portfolio decisions, operating models and business value.",
    "briefings": "Executive AI Briefings by Jair Ribeiro: plain-language explanations of AI capabilities, enterprise operating choices, ownership and business value.",
    "about": "Jair Ribeiro's career from enterprise IT and IBM Watson in 2016 to business-facing AI, Data and Analytics leadership across international teams.",
    "certifications": "Selected AI, data and leadership credentials covering agentic AI, Responsible AI, GenAI strategy, data platforms, product and technical foundations.",
    "presence": "Selected speaking, publications and externally documented contributions across enterprise AI, Data, responsible adoption and governance.",
    "cv": "Download Jair Ribeiro’s executive PDF or recruitment-ready PDF CV for applicant tracking systems.",
    "welcome": "A personal introduction to Jair Ribeiro’s enterprise AI and Data leadership, published perspectives and executive advisory work.",
    "contact": "Contact Jair Ribeiro about enterprise AI and Data mandates involving strategy, portfolio decisions, cross-functional delivery, governance and adoption.",
    "advisory": "Executive AI and Data advisory with Jair Ribeiro: independent decision review, portfolio priorities, governance, adoption and operating-model choices.",
    "advisory-market-signals": "Swedish AI & Data Market Intelligence for Executive Decision-Making: sourced analysis of AI adoption, workforce demand, business conditions, sourcing, and regional evidence, with executive decision briefs.",
    "advisory-market-demo": "Public historical research sample of selected senior AI and Data advertisements from June–August 2026; not the current full Market Signals Advisory edition.",
    "advisory-scorecard": "AI Portfolio Prioritization Scorecard: selective pro-bono executive service for comparing AI initiatives by value, feasibility, capacity, adoption, data readiness and controls. Individual approval required.",
    "privacy": "Privacy notice for Jair Ribeiro’s portfolio and Premium Reader library: information collected, access, correspondence, website measurement and GDPR rights.",
    "enterprise": "Enterprise AI & Data experience across strategy, portfolio, operating models, governance, adoption and technical judgment.",
    "transformation": "AI transformation and adoption experience connecting experimentation with capability building, workflow change, governance and scale-readiness.",
    "governance": "AI governance and operating-model experience across decision rights, lifecycle ownership, Responsible AI, data trust and scale-readiness.",
    "ai-data-governance": "Enterprise AI governance and operating-model design: central decision responsibilities, distributed business ownership, lifecycle checkpoints and data stewardship.",
    "consulting": "Business-driven AI and consulting experience connecting problem framing and executive dialogue with enterprise operating reality.",
}


def _person_schema() -> dict[str, object]:
    return {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": "Jair Ribeiro",
        "jobTitle": "Enterprise AI & Data Leader",
        "description": DESCRIPTIONS["home"],
        "email": f"mailto:{EMAIL}",
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Gothenburg",
            "addressCountry": "SE",
        },
        "sameAs": [LINKEDIN, MEDIUM],
        "image": SOCIAL_IMAGE,
        "knowsAbout": [
            "Enterprise AI",
            "Data and Analytics",
            "AI Strategy",
            "AI Governance",
            "Responsible AI",
            "AI Adoption",
            "AI Operating Models",
            "Data Governance",
        ],
    }


def _article_schema(article: ArticleMeta) -> dict[str, object]:
    canonical = article_url(article)
    return {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": article.title,
        "description": article.seo_description,
        "datePublished": article.published_iso,
        "dateModified": article.published_iso,
        "mainEntityOfPage": {"@type": "WebPage", "@id": canonical},
        "image": [article_social_image_url(article)],
        "author": {
            "@type": "Person",
            "name": "Jair Ribeiro",
            "url": "https://jairribeiro.com/",
            "sameAs": [LINKEDIN, MEDIUM],
        },
        "publisher": {
            "@type": "Person",
            "name": "Jair Ribeiro",
            "url": "https://jairribeiro.com/",
        },
        "articleSection": article.topic,
        "keywords": list(article.tags),
    }


def inject_metadata(page: str, title: str) -> None:
    """Add page metadata without third-party tracking."""
    description = DESCRIPTIONS.get(page, DESCRIPTIONS["home"])
    keywords = HOME_KEYWORDS if page == "home" else ""
    person = _person_schema()
    edition_canonical = ""
    edition_schema = None
    if page == "advisory-market-signals":
        # Public-safe, dated edition metadata; never trust query parameters
        # without an exact match in the independently approved catalogue.
        try:
            import streamlit as st
            from market_signals_publications import find_publication, edition_href
            edition_key = str(st.query_params.get("edition") or "")
            perspective = str(st.query_params.get("perspective") or "executive")
            entry = find_publication(edition_key)
            if entry is not None and perspective in entry["perspectives"]:
                reader = entry["perspectives"][perspective]
                issue_date = str(reader.get("published_on") or entry["published_on"])
                description = (reader["lead"] + " Published " + issue_date
                               + ". Free full research after verified registration.")
                edition_canonical = "https://jairribeiro.com/" + edition_href(
                    edition_key, perspective)
                edition_schema = {
                    "@context":"https://schema.org",
                    "@type":"CreativeWork",
                    "name":reader["title"],
                    "description":description,
                    "datePublished":issue_date,
                    "inLanguage":"en",
                    "isAccessibleForFree":True,
                    "audience":{"@type":"Audience","audienceType":reader["audience"]},
                    "author":{"@type":"Person","name":"Jair Ribeiro",
                              "url":"https://jairribeiro.com/"},
                    "publisher":{"@type":"Person","name":"Jair Ribeiro"},
                    "url":edition_canonical,
                }
        except (ValueError, KeyError, TypeError, OSError, RuntimeError):
            # Unknown or draft editions have no indexed edition-specific
            # canonical and cannot acquire publication metadata.
            edition_canonical = ""
            edition_schema = None
    script = rf"""
<script>
(() => {{
  const doc = window.parent.document;
  const page = {json.dumps(page)};
  const title = {json.dumps(title)};
  const description = {json.dumps(description)};
  const keywords = {json.dumps(keywords)};
  const socialImage = {json.dumps(SOCIAL_IMAGE)};
  const socialAlt = "Jair Ribeiro — Enterprise AI & Data Leader";
  const base = "https://jairribeiro.com/";
  const editionCanonical = {json.dumps(edition_canonical)};
  const editionSchema = {json.dumps(edition_schema)};
  const canonical = editionCanonical || (page === 'home'
    ? base
    : page === 'welcome' ? base + 'welcome'
    : page === 'ai-data-governance'
      ? base.replace(/\/$/, '') + '/ai-data-governance'
      : page === 'briefings'
        ? base.replace(/\/$/, '') + '/briefings'
        : base + '?page=' + encodeURIComponent(page));
  doc.title = title;

  const meta = (selector, attr, key, value) => {{
    let el = doc.head.querySelector(selector);
    if (!el) {{
      el = doc.createElement('meta');
      el.setAttribute(attr, key);
      doc.head.appendChild(el);
    }}
    el.setAttribute('content', value);
  }};

  meta('meta[name="description"]', 'name', 'description', description);
  meta('meta[name="author"]', 'name', 'author', 'Jair Ribeiro');
  if (keywords) {{
    meta('meta[name="keywords"]', 'name', 'keywords', keywords);
  }} else {{
    // Clear home/article keywords on an unrelated internal page.
    doc.head.querySelector('meta[name="keywords"]')?.remove();
  }}
  meta('meta[name="robots"]', 'name', 'robots', page === 'welcome' ? 'noindex,follow' : 'index,follow,max-image-preview:large');
  meta('meta[property="og:title"]', 'property', 'og:title', title);
  meta('meta[property="og:description"]', 'property', 'og:description', description);
  meta('meta[property="og:type"]', 'property', 'og:type', 'profile');
  meta('meta[property="og:site_name"]', 'property', 'og:site_name', 'Jair Ribeiro');
  meta('meta[property="og:url"]', 'property', 'og:url', canonical);
  meta('meta[property="og:image"]', 'property', 'og:image', socialImage);
  meta('meta[property="og:image:secure_url"]', 'property', 'og:image:secure_url', socialImage);
  meta('meta[property="og:image:type"]', 'property', 'og:image:type', 'image/png');
  meta('meta[property="og:image:width"]', 'property', 'og:image:width', '1200');
  meta('meta[property="og:image:height"]', 'property', 'og:image:height', '630');
  meta('meta[property="og:image:alt"]', 'property', 'og:image:alt', socialAlt);
  meta('meta[name="twitter:card"]', 'name', 'twitter:card', 'summary_large_image');
  meta('meta[name="twitter:title"]', 'name', 'twitter:title', title);
  meta('meta[name="twitter:description"]', 'name', 'twitter:description', description);
  meta('meta[name="twitter:image"]', 'name', 'twitter:image', socialImage);
  meta('meta[name="twitter:image:alt"]', 'name', 'twitter:image:alt', socialAlt);

  doc.head.querySelectorAll('meta[property^="article:"]').forEach(el => el.remove());
  const oldArticleSchema = doc.head.querySelector('script[data-jair-article]');
  if (oldArticleSchema) oldArticleSchema.remove();

  let canonicalLink = doc.head.querySelector('link[rel="canonical"]');
  if (!canonicalLink) {{
    canonicalLink = doc.createElement('link');
    canonicalLink.setAttribute('rel', 'canonical');
    doc.head.appendChild(canonicalLink);
  }}
  canonicalLink.setAttribute('href', canonical);

  let schema = doc.head.querySelector('script[data-jair-person]');
  if (!schema) {{
    schema = doc.createElement('script');
    schema.setAttribute('type', 'application/ld+json');
    schema.setAttribute('data-jair-person', 'true');
    doc.head.appendChild(schema);
  }}
  const person = {json.dumps(person)};
  person.url = base;
  schema.textContent = JSON.stringify(person);

  // One CreativeWork identity per exact, approved, dated publication route.
  const priorMarketSchema = doc.head.querySelector('script[data-jair-market-edition]');
  if (editionSchema) {{
    let marketSchema = priorMarketSchema;
    if (!marketSchema) {{
      marketSchema = doc.createElement('script');
      marketSchema.type = 'application/ld+json';
      marketSchema.setAttribute('data-jair-market-edition', 'true');
      doc.head.appendChild(marketSchema);
    }}
    marketSchema.textContent = JSON.stringify(editionSchema);
  }} else {{
    priorMarketSchema?.remove();
  }}
}})();
</script>
"""
    components.html(script, height=0, width=0)


def inject_article_metadata(article: ArticleMeta) -> None:
    """Inject article SEO metadata and bind footer sharing behavior."""
    from thinking_social import ensure_article_social_assets

    try:
        ensure_article_social_assets(article)
    except OSError:
        pass

    canonical = article_url(article)
    social_image = article_social_image_url(article)
    person = _person_schema()
    article_schema = _article_schema(article)
    tags = ", ".join(article.tags)

    script = rf"""
<script>
(() => {{
  const win = window.parent;
  const doc = win.document;
  const title = {json.dumps(article.seo_title)};
  const description = {json.dumps(article.seo_description)};
  const socialTitle = {json.dumps(article.social_title)};
  const socialDescription = {json.dumps(article.social_description)};
  const canonical = {json.dumps(canonical)};
  const socialImage = {json.dumps(social_image)};
  const socialAlt = {json.dumps(article.title + ' — Jair Ribeiro')};
  const tags = {json.dumps(tags)};
  doc.title = title;

  const meta = (selector, attr, key, value) => {{
    let el = doc.head.querySelector(selector);
    if (!el) {{
      el = doc.createElement('meta');
      el.setAttribute(attr, key);
      doc.head.appendChild(el);
    }}
    el.setAttribute('content', value);
  }};

  meta('meta[name="description"]', 'name', 'description', description);
  meta('meta[name="author"]', 'name', 'author', 'Jair Ribeiro');
  meta('meta[name="keywords"]', 'name', 'keywords', tags);
  meta('meta[name="robots"]', 'name', 'robots', 'index,follow,max-image-preview:large');
  meta('meta[property="og:title"]', 'property', 'og:title', socialTitle);
  meta('meta[property="og:description"]', 'property', 'og:description', socialDescription);
  meta('meta[property="og:type"]', 'property', 'og:type', 'article');
  meta('meta[property="og:site_name"]', 'property', 'og:site_name', 'Jair Ribeiro');
  meta('meta[property="og:url"]', 'property', 'og:url', canonical);
  meta('meta[property="og:image"]', 'property', 'og:image', socialImage);
  meta('meta[property="og:image:secure_url"]', 'property', 'og:image:secure_url', socialImage);
  meta('meta[property="og:image:type"]', 'property', 'og:image:type', 'image/png');
  meta('meta[property="og:image:width"]', 'property', 'og:image:width', '1200');
  meta('meta[property="og:image:height"]', 'property', 'og:image:height', '630');
  meta('meta[property="og:image:alt"]', 'property', 'og:image:alt', socialAlt);
  meta('meta[name="twitter:card"]', 'name', 'twitter:card', 'summary_large_image');
  meta('meta[name="twitter:title"]', 'name', 'twitter:title', socialTitle);
  meta('meta[name="twitter:description"]', 'name', 'twitter:description', socialDescription);
  meta('meta[name="twitter:image"]', 'name', 'twitter:image', socialImage);
  meta('meta[name="twitter:image:alt"]', 'name', 'twitter:image:alt', socialAlt);
  meta('meta[property="article:published_time"]', 'property', 'article:published_time', {json.dumps(article.published_iso)});
  meta('meta[property="article:modified_time"]', 'property', 'article:modified_time', {json.dumps(article.published_iso)});
  meta('meta[property="article:author"]', 'property', 'article:author', 'Jair Ribeiro');
  meta('meta[property="article:section"]', 'property', 'article:section', {json.dumps(article.topic)});

  let canonicalLink = doc.head.querySelector('link[rel="canonical"]');
  if (!canonicalLink) {{
    canonicalLink = doc.createElement('link');
    canonicalLink.setAttribute('rel', 'canonical');
    doc.head.appendChild(canonicalLink);
  }}
  canonicalLink.setAttribute('href', canonical);

  let personSchema = doc.head.querySelector('script[data-jair-person]');
  if (!personSchema) {{
    personSchema = doc.createElement('script');
    personSchema.setAttribute('type', 'application/ld+json');
    personSchema.setAttribute('data-jair-person', 'true');
    doc.head.appendChild(personSchema);
  }}
  const person = {json.dumps(person)};
  person.url = "https://jairribeiro.com/";
  personSchema.textContent = JSON.stringify(person);

  let articleSchema = doc.head.querySelector('script[data-jair-article]');
  if (!articleSchema) {{
    articleSchema = doc.createElement('script');
    articleSchema.setAttribute('type', 'application/ld+json');
    articleSchema.setAttribute('data-jair-article', 'true');
    doc.head.appendChild(articleSchema);
  }}
  articleSchema.textContent = JSON.stringify({json.dumps(article_schema)});

  if (!win.__jairCopyLinkBound) {{
    win.__jairCopyLinkBound = true;
    doc.addEventListener('click', async (event) => {{
      const button = event.target && event.target.closest
        ? event.target.closest('[data-copy-url]')
        : null;
      if (!button) return;
      event.preventDefault();
      const url = String(button.dataset.copyUrl || '');
      if (!url) return;
      let copied = false;
      try {{
        if (win.navigator && win.navigator.clipboard && win.navigator.clipboard.writeText) {{
          await win.navigator.clipboard.writeText(url);
          copied = true;
        }}
      }} catch (_) {{}}
      if (!copied) {{
        const temp = doc.createElement('textarea');
        temp.value = url;
        temp.setAttribute('readonly', '');
        temp.style.position = 'fixed';
        temp.style.opacity = '0';
        doc.body.appendChild(temp);
        temp.select();
        try {{ copied = doc.execCommand('copy'); }} catch (_) {{}}
        temp.remove();
      }}
      const scope = button.closest('.article-share');
      const status = scope ? scope.querySelector('[data-copy-status]') : null;
      if (status) {{
        status.textContent = copied ? 'Copied' : 'Copy failed';
        win.setTimeout(() => {{ status.textContent = ''; }}, 2200);
      }}
    }}, true);
  }}
}})();
</script>
"""
    components.html(script, height=0, width=0)

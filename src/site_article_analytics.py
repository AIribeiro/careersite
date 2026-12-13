from __future__ import annotations

import json

import streamlit.components.v1 as components

from site_analytics import ANALYTICS_PUBLISHABLE_KEY, ANALYTICS_TABLE, ANALYTICS_URL, ENTRY_DOMAIN_JS
from thinking_articles import ArticleMeta


def inject_article_analytics(
    page: str,
    article: ArticleMeta | None,
    *,
    source: str = "streamlit",
) -> None:
    """Track article opens, reads and shares without persistent visitor identity."""
    if source not in {"streamlit", "lovable"}:
        raise ValueError(f"Unsupported analytics source: {source}")

    endpoint = f"{ANALYTICS_URL.rstrip('/')}/rest/v1/{ANALYTICS_TABLE}"
    article_payload = None
    if article is not None:
        article_payload = {
            "slug": article.slug,
            "title": article.title,
            "kind": getattr(article, "kind", "Article") or "Article",
            "topic": getattr(article, "topic", None) or getattr(article, "category", None) or "Uncategorized",
            "published_date": str(getattr(article, "published_iso", "") or "")[:10] or None,
        }

    script = f"""
<script>
(() => {{
  const win = window.parent;
  const doc = win.document;
  const statisticsAllowed = () => {{
    try {{ return win.localStorage.getItem('jair_statistics_choice_v1') === 'yes'; }} catch (_) {{ return false; }}
  }};
  if (!statisticsAllowed()) return;
  const endpoint = {json.dumps(endpoint)};
  const apiKey = {json.dumps(ANALYTICS_PUBLISHABLE_KEY)};
  const source = {json.dumps(source)};
{ENTRY_DOMAIN_JS}
  const page = {json.dumps(page)};
  const currentArticle = {json.dumps(article_payload)};

  const SESSION_TIMEOUT_MS = 30 * 60 * 1000;
  const FIRST_HEARTBEAT_MS = 5000;
  const HEARTBEAT_MS = 10000;
  const sessionKey = 'jair_hq_session_v1';
  const startedKey = 'jair_hq_started_v3';
  const engagedKey = 'jair_hq_engaged_v3';
  const lastActiveKey = 'jair_hq_last_active_v3';

  const makeSessionId = () => (win.crypto && win.crypto.randomUUID)
    ? win.crypto.randomUUID()
    : 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {{
        const r = Math.random() * 16 | 0;
        const v = c === 'x' ? r : (r & 0x3 | 0x8);
        return v.toString(16);
      }});

  let sessionId = '';
  let startedAt = 0;

  const ensureArticleSession = () => {{
    if (!statisticsAllowed()) return;
    const previousSessionId = sessionId;
    if (win.__jairAnalyticsEnsureFreshSession) {{
      win.__jairAnalyticsEnsureFreshSession();
    }}

    let storedSessionId = win.sessionStorage.getItem(sessionKey) || '';
    let storedStartedAt = Number(win.sessionStorage.getItem(startedKey) || 0);
    let storedLastActiveAt = Number(win.sessionStorage.getItem(lastActiveKey) || 0);
    const now = Date.now();

    if (
      !storedSessionId || !storedStartedAt || storedStartedAt > now ||
      !storedLastActiveAt || now - storedLastActiveAt > SESSION_TIMEOUT_MS
    ) {{
      storedSessionId = makeSessionId();
      storedStartedAt = now;
      storedLastActiveAt = now;
      win.sessionStorage.setItem(sessionKey, storedSessionId);
      win.sessionStorage.setItem(startedKey, String(storedStartedAt));
      win.sessionStorage.setItem(engagedKey, '0');
      win.sessionStorage.setItem(lastActiveKey, String(storedLastActiveAt));
      win.sessionStorage.removeItem('jair_hq_last_view_v1');
      win.sessionStorage.removeItem('jair_hq_last_article_view_v1');
    }}

    sessionId = storedSessionId;
    startedAt = storedStartedAt;
    return Boolean(previousSessionId && previousSessionId !== sessionId);
  }};

  ensureArticleSession();

  const attributionKey = 'jair_hq_attribution_v1';
  const params = entryAttributionParams;
  let attribution = {{ source: null, role: null, utm_source: null, utm_medium: null, utm_campaign: null }};
  try {{
    attribution = JSON.parse(win.sessionStorage.getItem(attributionKey) || 'null') || attribution;
  }} catch (_) {{}}

  const incomingSource = (
    params.get('source') || params.get('utm_source') || params.get('src') || ''
  ).trim().toLowerCase().slice(0, 100) || null;
  const incomingRole = (params.get('role') || '').trim().slice(0, 120) || null;
  const incomingUtmSource = (params.get('utm_source') || params.get('src') || '')
    .trim().toLowerCase().slice(0, 100) || null;
  const incomingMedium = (params.get('utm_medium') || '').trim().toLowerCase()
    .replace(/[^a-z0-9_-]/g, '').slice(0, 32) || null;
  const incomingCampaign = (params.get('utm_campaign') || '').trim().slice(0, 100) || null;
  const incomingContent = (params.get('utm_content') || '').trim().slice(0, 100) || null;
  // Keep article and page collectors consistent even when sharing clients
  // append their own UTM source. Normalize casing, never infer the referrer.
  for (const key of ['source', 'utm_source']) {{
    if (attribution[key]) attribution[key] = String(attribution[key]).trim().toLowerCase().slice(0, 100) || null;
  }}
  if (incomingSource || incomingRole || incomingUtmSource || incomingMedium || incomingCampaign || incomingContent) {{
    attribution = {{
      source: incomingSource || attribution.source || null,
      role: incomingRole || attribution.role || null,
      utm_source: incomingUtmSource || attribution.utm_source || null,
      utm_medium: incomingMedium || attribution.utm_medium || null,
      utm_campaign: incomingCampaign || attribution.utm_campaign || null,
      utm_content: incomingContent,
    }};
    win.sessionStorage.setItem(attributionKey, JSON.stringify(attribution));
  }}

  const isExcludedTestTraffic = () => (
    String(attribution.source || '').toLowerCase() === 'application' &&
    String(attribution.role || '').toLowerCase() === 'test'
  );

  const referrerHost = () => {{
    try {{
      if (!doc.referrer || (entryContext.masked && isBrandedHostname(entryContext.domain))) return null;
      const host = new URL(doc.referrer).hostname.toLowerCase();
      return host && !isBrandedHostname(host) && host !== nativeEntryHost
        ? host.slice(0, 255) : null;
    }} catch (_) {{
      return null;
    }}
  }};

  win.__jairArticleContext = currentArticle;
  if (!win.__jairArticleAnalyticsState) {{
    win.__jairArticleAnalyticsState = {{
      slug: null,
      lastTick: win.performance ? win.performance.now() : Date.now(),
      engagedMs: 0,
    }};
  }}
  const state = win.__jairArticleAnalyticsState;

  const articleStorageKey = (sid, slug) => `jair_hq_article_engaged_v2:${{sid}}:${{slug}}`;
  const syncArticleState = () => {{
    if (!statisticsAllowed()) return;
    ensureArticleSession();
    const article = win.__jairArticleContext;
    const slug = article && article.slug ? String(article.slug) : null;
    if (state.slug === slug && state.sessionId === sessionId) return;
    state.slug = slug;
    state.sessionId = sessionId;
    state.lastTick = win.performance ? win.performance.now() : Date.now();
    state.engagedMs = slug
      ? Math.max(0, Number(win.sessionStorage.getItem(articleStorageKey(sessionId, slug)) || 0))
      : 0;
  }};

  const updateArticleEngagement = () => {{
    if (!statisticsAllowed()) return;
    syncArticleState();
    if (!state.slug) return;
    const nowPerf = win.performance ? win.performance.now() : Date.now();
    const delta = Math.max(0, Math.min(5000, nowPerf - state.lastTick));
    state.lastTick = nowPerf;
    if (doc.visibilityState === 'visible') {{
      state.engagedMs = Math.min(86400000, state.engagedMs + delta);
      win.sessionStorage.setItem(articleStorageKey(sessionId, state.slug), String(Math.round(state.engagedMs)));
      win.sessionStorage.setItem(lastActiveKey, String(Date.now()));
    }}
  }};

  const send = (eventName, {{ slug = null, action = null, target = null }} = {{}}) => {{
    if (!statisticsAllowed()) return;
    // Preserve tagged test events in the raw event stream for diagnostics.
    // Ignore stale background timer emissions that would fabricate new
    // article sessions in a long-hidden browser tab.
    const activeAt = Number(win.sessionStorage.getItem(lastActiveKey) || 0);
    if (doc.visibilityState !== 'visible' && activeAt &&
        Date.now() - activeAt > SESSION_TIMEOUT_MS) return;
    updateArticleEngagement();
    const effectiveSlug = slug || (win.__jairArticleContext && win.__jairArticleContext.slug) || null;
    const articleMs = effectiveSlug && state.slug === effectiveSlug ? Math.round(state.engagedMs) : 0;
    const sessionEngagedMs = Math.max(0, Number(win.sessionStorage.getItem(engagedKey) || 0));
    const payload = {{
      // Use available first-party device context for audience reporting.
      ...(win.__jairAnalyticsClientContext ? win.__jairAnalyticsClientContext() : {{}}),
      event_name: eventName,
      page: String(page || 'thinking').slice(0, 64),
      lens: null,
      target: target ? String(target).slice(0, 500) : (effectiveSlug ? String(effectiveSlug).slice(0, 500) : null),
      source,
      session_id: sessionId,
      referrer_host: referrerHost(),
      entry_domain: entryContext.domain,
      entry_domain_evidence: entryContext.evidence,
      attribution_source: attribution.source,
      attribution_role: attribution.role,
      utm_source: attribution.utm_source,
      utm_medium: attribution.utm_medium || null,
      utm_campaign: attribution.utm_campaign,
      utm_content: attribution.utm_content || null,
      session_elapsed_ms: Math.round(Math.min(86400000, Math.max(0, Date.now() - startedAt))),
      engaged_ms: Math.round(Math.min(86400000, sessionEngagedMs)),
      article_slug: effectiveSlug ? String(effectiveSlug).slice(0, 160) : null,
      article_action: action ? String(action).slice(0, 32) : null,
      content_kind: win.__jairArticleContext ? 'article' : 'page',
      tracking_version: 8,
      scroll_depth: win.__jairAnalyticsScrollDepth ? win.__jairAnalyticsScrollDepth() : null,
      article_engaged_ms: effectiveSlug ? Math.min(86400000, Math.max(0, articleMs)) : null,
    }};

    fetch(endpoint, {{
      method: 'POST',
      mode: 'cors',
      keepalive: true,
      headers: {{
        'apikey': apiKey,
        'Content-Type': 'application/json',
        'Prefer': 'return=minimal'
      }},
      body: JSON.stringify(payload)
    }}).catch(() => {{}});
  }};

  const scheduleFirstArticleHeartbeat = () => {{
    if (!statisticsAllowed()) return;
    const article = win.__jairArticleContext;
    if (!article || !article.slug) return;
    ensureArticleSession();
    const token = `${{sessionId}}|${{article.slug}}`;
    if (win.__jairArticleFirstHeartbeatToken === token) return;
    win.__jairArticleFirstHeartbeatToken = token;
    win.setTimeout(() => {{
      const current = win.__jairArticleContext;
      const ensure = win.__jairArticleEnsureSession;
      if (ensure) ensure();
      if (!statisticsAllowed()) return;
      const currentSessionId = win.sessionStorage.getItem(sessionKey) || '';
      if (
        current && current.slug === article.slug &&
        currentSessionId === sessionId &&
        doc.visibilityState === 'visible' &&
        win.__jairArticleSend
      ) {{
        win.__jairArticleSend('engagement_ping', {{ slug: article.slug }});
      }}
    }}, FIRST_HEARTBEAT_MS);
  }};

  const recordArticleView = () => {{
    if (!statisticsAllowed()) return;
    const article = win.__jairArticleContext;
    if (!article || !article.slug) return;
    ensureArticleSession();
    const signature = `${{sessionId}}|${{article.slug}}|${{win.location.href}}`;
    const now = Date.now();
    let last = null;
    try {{ last = JSON.parse(win.sessionStorage.getItem('jair_hq_last_article_view_v1') || 'null'); }} catch (_) {{}}
    if (win.__jairArticleLastDocumentView !== signature) {{
      win.__jairArticleLastDocumentView = signature;
      send('article_view', {{ slug: article.slug }});
      win.sessionStorage.setItem('jair_hq_last_article_view_v1', JSON.stringify({{ signature, at: now }}));
    }}
    scheduleFirstArticleHeartbeat();
  }};

  win.__jairArticleEnsureSession = ensureArticleSession;
  win.__jairArticleUpdateEngagement = updateArticleEngagement;
  win.__jairArticleSend = send;
  win.__jairArticleRecordView = recordArticleView;
  win.__jairArticleScheduleFirstHeartbeat = scheduleFirstArticleHeartbeat;

  syncArticleState();
  recordArticleView();

  if (!win.__jairArticleAnalyticsBound) {{
    win.__jairArticleAnalyticsBound = true;

    win.setInterval(() => {{
      // Only a visible tab can create a new article-view session.
      if (doc.visibilityState !== 'visible') return;
      const ensure = win.__jairArticleEnsureSession;
      const update = win.__jairArticleUpdateEngagement;
      const changed = ensure ? ensure() : false;
      if (changed && win.__jairArticleRecordView) win.__jairArticleRecordView();
      if (update) update();
    }}, 1000);

    win.setInterval(() => {{
      const article = win.__jairArticleContext;
      if (article && article.slug && doc.visibilityState === 'visible' && win.__jairArticleSend) {{
        win.__jairArticleSend('engagement_ping', {{ slug: article.slug }});
      }}
    }}, HEARTBEAT_MS);

    doc.addEventListener('visibilitychange', () => {{
      const ensure = win.__jairArticleEnsureSession;
      const update = win.__jairArticleUpdateEngagement;
      const article = win.__jairArticleContext;
      if (doc.visibilityState === 'visible') {{
        const changed = ensure ? ensure() : false;
        if (changed && win.__jairArticleRecordView) win.__jairArticleRecordView();
        if (update) update();
      }} else {{
        if (update) update();
        if (article && article.slug && win.__jairArticleSend) {{
          win.__jairArticleSend('engagement_ping', {{ slug: article.slug }});
        }}
      }}
    }});

    win.addEventListener('pagehide', () => {{
      const update = win.__jairArticleUpdateEngagement;
      if (update) update();
      const article = win.__jairArticleContext;
      if (article && article.slug && win.__jairArticleSend) {{
        win.__jairArticleSend('engagement_ping', {{ slug: article.slug }});
      }}
    }});

    doc.addEventListener('click', (event) => {{
      const el = event.target && event.target.closest
        ? event.target.closest('[data-hq-event], a[href], button[data-copy-url]')
        : null;
      if (!el) return;

      const raw = String(el.dataset.hqEvent || '').toLowerCase();
      const href = String(el.getAttribute('href') || '');
      const article = win.__jairArticleContext;

      if (raw.startsWith('article_share_') && article && article.slug) {{
        const action = raw.replace('article_share_', '').slice(0, 32) || 'unknown';
        if (win.__jairArticleSend) win.__jairArticleSend('article_share', {{ slug: article.slug, action }});
        return;
      }}

      if (href) {{
        try {{
          const destination = new URL(href, win.location.href);
          const slug = destination.searchParams.get('article');
          if (slug) {{
            if (win.__jairArticleSend) win.__jairArticleSend('article_click', {{ slug: slug.toLowerCase().slice(0, 160) }});
          }}
        }} catch (_) {{}}
      }}
    }}, true);
  }}
}})();
</script>
"""
    components.html(script, height=0, width=0)

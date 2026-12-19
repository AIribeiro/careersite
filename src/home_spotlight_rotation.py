"""Browser-side rotation for the Home spotlight, with local-only repeat avoidance."""
from __future__ import annotations

ROTATION_JS = r"""
<script>
(() => {
  const win = window.parent, doc = win.document;
  const key = "jair_home_spotlight_v2";
  const kinds = new Set(["article", "briefing", "weekly_ai", "handbook"]);
  const isHome = () => {
    const page = new URLSearchParams(win.location.search).get("page");
    return !page || page === "home";
  };
  // Only editorial IDs and format names are kept on this device. No visitor
  // ID, personal data or rotation history is transmitted to the server.
  function readHistory() {
    for (const name of ["localStorage", "sessionStorage"]) {
      try {
        const raw = win[name].getItem(key);
        if (!raw) continue;
        const data = JSON.parse(raw);
        if (Array.isArray(data)) return data.filter(r => r && typeof r.slug === "string" && kinds.has(r.content_type)).slice(-40);
      } catch (_) {}
    }
    return Array.isArray(win.__jairHomeSpotlightHistory) ? win.__jairHomeSpotlightHistory : [];
  }
  function saveHistory(history) {
    history = history.slice(-40);
    win.__jairHomeSpotlightHistory = history;
    for (const name of ["localStorage", "sessionStorage"]) {
      try { win[name].setItem(key, JSON.stringify(history)); } catch (_) {}
    }
  }
  // Prefer unseen candidates, then the longest-unseen format. Inside that
  // format, relevance weights determine the draw. Only reset after exhaustion.
  function pick(pool, history) {
    const last = history[history.length - 1];
    let candidates = pool.filter(item => !history.some(old => old.slug === item.slug));
    if (!candidates.length) {
      history = last ? [last] : [];
      candidates = pool.filter(item => !last || item.slug !== last.slug);
    }
    if (!candidates.length) candidates = pool.slice();
    const availableKinds = [...new Set(candidates.map(item => item.content_type))];
    const lastIndex = kind => {
      for (let i = history.length - 1; i >= 0; --i) if (history[i].content_type === kind) return i;
      return -1;
    };
    const oldest = Math.min(...availableKinds.map(lastIndex));
    const leastRecent = availableKinds.filter(kind => lastIndex(kind) === oldest);
    const kind = leastRecent[Math.floor(Math.random() * leastRecent.length)];
    const group = candidates.filter(item => item.content_type === kind);
    const weight = item => Math.max(.05, Number(item.score) || .05);
    let draw = Math.random() * group.reduce((sum, item) => sum + weight(item), 0);
    let chosen = group[group.length - 1];
    for (const item of group) {
      draw -= weight(item);
      if (draw <= 0) { chosen = item; break; }
    }
    return {chosen, history};
  }

  function show(root, item) {
    const story = root.querySelector(".home-featured-story");
    if (!story) return false;
    const media = story.querySelector(".home-featured-media");
    const title = story.querySelector("h2 a");
    const action = story.querySelector(".home-featured-read");
    const kind = story.querySelector(".home-featured-kind");
    const deck = story.querySelector(".home-featured-deck");
    const meta = story.querySelector(".home-featured-date");
    if (![media, title, action, kind, deck, meta].every(Boolean)) return false;
    const prefix = item.content_type === "handbook" ?
      "handbooks_home_spotlight_" + item.slug : "home_featured_article";
    for (const [link, place] of [[media, "image"], [title, "title"], [action, "open"]]) {
      link.setAttribute("href", item.href);
      link.setAttribute("data-hq-content-slug", item.slug);
      link.setAttribute("data-hq-content-type", item.content_type);
      link.setAttribute("data-hq-event", prefix + "_" + place);
    }
    media.setAttribute("aria-label", "Explore " + item.title);
    title.textContent = item.title;
    kind.textContent = item.kind_topic;
    deck.textContent = item.deck;
    meta.textContent = item.meta;
    action.textContent = item.action + " →";
    story.dataset.spotlightType = item.content_type;
    function fallback() {
      const label = doc.createElement("span");
      label.className = "home-featured-art-fallback";
      label.setAttribute("aria-hidden", "true");
      label.textContent = item.art_label;
      media.replaceChildren(label);
      story.dataset.spotlightNoArt = "true";
    }
    if (item.image_url && /^(https:\/\/|app\/static\/)/.test(item.image_url)) {
      const image = doc.createElement("img");
      image.alt = item.image_alt;
      image.loading = "lazy";
      image.decoding = "async";
      image.addEventListener("error", () => { if (media.contains(image)) fallback(); }, {once:true});
      image.src = item.image_url;
      story.dataset.spotlightNoArt = "false";
      media.replaceChildren(image);
    } else fallback();
    return true;
  }
  function mount(root) {
    if (root.dataset.spotlightMounted) return true;
    let pool;
    try {
      pool = JSON.parse(root.getAttribute("data-home-spotlight-pool") || "[]");
      pool = pool.filter(r => r && kinds.has(r.content_type) && /^[a-z0-9][a-z0-9-]*$/.test(r.slug)
        && /^\?page=(thinking|briefing|handbooks)(?:&article=[a-z0-9-]+|#handbook-[a-z0-9-]+)$/.test(r.href));
    } catch (_) { return false; }
    if (!pool.length) return false;
    const rotate = () => {
      if (!isHome() || !root.isConnected) return;
      const selection = pick(pool, readHistory());
      if (selection.chosen && show(root, selection.chosen)) {
        const item = selection.chosen;
        saveHistory([...selection.history, {slug:item.slug, content_type:item.content_type}]);
      }
    };
    const button = root.querySelector(".home-spotlight-next");
    if (button && pool.length > 1) {
      button.hidden = false;
      button.addEventListener("click", rotate);
    }
    if (win.__jairHomeSpotlightRestore) win.removeEventListener("pageshow", win.__jairHomeSpotlightRestore);
    win.__jairHomeSpotlightRestore = event => { if (event.persisted) rotate(); };
    win.addEventListener("pageshow", win.__jairHomeSpotlightRestore);
    root.dataset.spotlightMounted = "true";
    rotate();
    return true;
  }
  function start(remaining) {
    if (!isHome()) return;
    const roots = doc.querySelectorAll("[data-home-spotlight-pool]");
    if (roots.length && mount(roots[roots.length - 1])) return;
    if (remaining > 0) win.setTimeout(() => start(remaining - 1), 150);
  }
  start(40);
})();
</script>
"""


def mount_home_spotlight() -> None:
    import streamlit.components.v1 as components
    components.html(ROTATION_JS, height=0, width=0, scrolling=False)

(() => {
  "use strict";
  const nav = document.querySelector(".jr-nav");
  if (!nav) return;
  const $ = sel => document.querySelector(sel);
  const all = sel => [...document.querySelectorAll(sel)];
  const menu = $(".jr-directory");
  const pendingKey = "jr:pending:1";
  const route = url => {
    const q = url.searchParams;
    return [q.get("page") || (q.get("source") === "outreach" ? "welcome" : "home"),
      q.get("chapter"),q.get("view"),q.get("weekly_ai"),q.get("methodology"),q.get("article"),
      q.get("edition"),q.get("perspective"),q.get("briefings_page")].map(v =>
        /^[a-z0-9_-]{1,190}$/i.test(v || "") ? v : "").join("|");
  };
  const id = route(new URL(location.href));
  const root = () => $('[data-testid="stMain"]') || document.scrollingElement;
  const label = () => {
    const title = $(".jr-trail [aria-current]")?.textContent || "";
    const key = nav.dataset.journey;
    if (key === "article" || key === "briefing" || key === "issue") {
      const heading = $(".site main h1")?.textContent.trim();
      if (heading) return heading.length > 58 ? heading.slice(0,55) + "…" : heading;
    }
    return title || $(".jr-panel [aria-current]")?.textContent || "portfolio";
  };
  const replace = info => {
    try { history.replaceState({...history.state, jrVisit:info}, ""); } catch {}
  };
  const save = anchor => {
    const info = history.state?.jrVisit;
    if (!info || info.id !== id) return;
    const details = all(".site main details");
    replace({...info, y:root().scrollTop, focus:anchor ? all(".site a").indexOf(anchor) : info.focus,
      open:details.flatMap((d,i)=>d.open ? [i] : [])});
  };
  let incoming;
  try {
    incoming = JSON.parse(sessionStorage.getItem(pendingKey) || "null");
    sessionStorage.removeItem(pendingKey);
  } catch {}
  if (!incoming || incoming.id !== id || Date.now()-incoming.time > 60000) incoming = null;
  const old = history.state?.jrVisit;
  if (!old || old.id !== id || incoming) {
    replace({id, from:incoming?.from || "", y:0, focus:-1});
  }
  const visit = history.state?.jrVisit;
  const backButtons = () => {
    const from = history.state?.jrVisit?.from;
    for (const button of all(".jr-back")) {
      button.hidden = !from;
      if (from) button.textContent = "← Back to " + from;
    }
  };
  backButtons();
  const close = focus => {
    if (!menu?.open) return;
    menu.open = false;
    if (focus) menu.querySelector("summary").focus({preventScroll:true});
  };
  const focusAt = el => {
    if (!el) return;
    if (!el.matches("a,button,summary,[tabindex]")) el.tabIndex = -1;
    el.focus({preventScroll:true});
  };
  const restore = state => {
    if (!state || state.id !== id) return;
    if (state.open) all(".site main details").forEach((d,i) => {d.open=state.open.includes(i)});
    const anchor = all(".site a")[state.focus];
    if (anchor) focusAt(anchor.closest(".jr-directory") ? $(".jr-directory summary") : anchor);
    root().scrollTop = state.y;
  };
  const goToSection = hash => {
    if (!/^#[a-z0-9_-]{1,100}$/i.test(hash)) return;
    const section = document.getElementById(hash.slice(1));
    if (!section || !section.closest(".site")) return;
    focusAt(section);
    section.scrollIntoView({block:"start",behavior:"instant"});
  };
  const again = window.__jrJourney?.nav === nav && window.__jrJourney.id === id;
  window.__jrJourney?.abort.abort();
  const abort = new AbortController();
  window.__jrJourney = {abort, id, nav};
  const listen = (target, type, fn, capture=false) => target.addEventListener(type, fn, {capture,signal:abort.signal});
  let touched = false;
  for (const name of ["pointerdown","wheel","keydown","touchstart"]) listen(window,name,()=>{touched=true},true);
  const position = () => {
    if (abort.signal.aborted || touched || route(new URL(location.href)) !== id) return;
    if (!incoming && visit?.open) restore(visit);
    else if (incoming?.hash || location.hash) goToSection(incoming?.hash || location.hash);
    else if (incoming) { root().scrollTop = 0; focusAt($(".site main h1") || $(".site h1")); }
  };
  if (!again || incoming) {
    requestAnimationFrame(position);
    setTimeout(position,240);
    setTimeout(position,720);
  }
  listen(window, "pageshow", e => {
    if (e.persisted) {backButtons(); restore(history.state?.jrVisit)}
  });
  listen(window,"popstate",e=>{
    if (route(new URL(location.href)) === id) {
      backButtons();
      requestAnimationFrame(()=>e.state?.jrVisit?.open ? restore(e.state.jrVisit) : goToSection(location.hash));
    }
  });
  listen(window, "keydown", e => { if (e.key==="Escape") close(true); });
  listen(document,"focusin",e=>{ if (!menu?.contains(e.target)) close(false) });
  if (menu) listen(menu,"toggle",()=>{
    if (!menu.open) return;
    const panel = menu.querySelector(".jr-panel");
    panel.scrollTop=0;
    const ratio = panel.getBoundingClientRect().width / (panel.offsetWidth || 1);
    panel.style.setProperty("--jr-panel-height", Math.floor(innerHeight * 0.75 / (ratio || 1))+"px");
  });
  listen(window,"click",e=>{
    if (!nav.isConnected || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const t=e.target;
    if (t.closest(".jr-close")) {close(true);return}
    if (!menu?.contains(t)) close(false);
    if (t.closest(".jr-back")) {
      e.preventDefault();
      save();
      history.back();
      return;
    }
    const a=t.closest(".site a[href]");
    if (!a || a.hasAttribute("download") || (a.target && a.target !== "_self")) return;
    const url=new URL(a.href, location.href);
    if (url.origin !== location.origin || url.pathname !== location.pathname) return;
    if (url.searchParams.has("token_hash") || url.searchParams.has("access_token")) return;
    save(a);
    close(false);
    const target=route(url);
    if (url.hash && url.search===location.search && document.getElementById(url.hash.slice(1))) {
      e.preventDefault();
      if (url.hash !== location.hash) history.pushState({...history.state,jrVisit:{id,from:label(),focus:-1,y:0}}, "",url);
      backButtons();
      goToSection(url.hash);
      return;
    }
    if (target===id) {
      if (!url.hash && url.search===location.search) {
        e.preventDefault();
        root().scrollTop=0;
        focusAt($(".site main h1"));
      }
      return;
    }
    const hash=/^#[a-z0-9_-]{1,100}$/i.test(url.hash) ? url.hash : "";
    try {
      sessionStorage.setItem(pendingKey,JSON.stringify({id:target,from:label(),time:Date.now(),hash}));
    } catch {}
  },true);
})();

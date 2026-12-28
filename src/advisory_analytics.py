"""Counts for Advisory public routes, workspace entries and PDF downloads."""
import logging

SERVICES = {
    "scorecard": "AI Portfolio Prioritization Scorecard",
    "decision": "AI Investment Decision Advisor",
    "rollout": "AI Rollout Readiness Advisor",
    "workshop": "Executive AI Leadership Workshop",
    "renewal": "AI Portfolio Renewal Advisor",
    "market-signals": "Market Signals",
}
PAGES = {
    "advisory": "Advisory overview",
    "advisory-access": "Advisory account & sign-in",
    "advisory-market-demo": "Market Signals · Historical sample",
    "advisory-leadership": SERVICES["workshop"],
    "work-value-loop": "AI Decision Studio",
    "work-value-demo": "AI Decision Studio · Case Lab",
    **{"advisory-" + key: title for key, title in SERVICES.items()},
}
WORKSPACES = {
    **SERVICES, "overview": "Member overview", "requests": "Advisory requests",
    "messages": "Messages", "account": "Account settings",
}
DOCUMENTS = {
    **SERVICES,
    "market-executive": "Market Signals · Executive",
    "market-jobseeker": "Market Signals · Jobseeker",
    "market-demo": "Market Signals · Historical sample",
    "market-brief": "Market Signals · Decision briefs",
    "market-archive": "Market Signals · Historical snapshots",
    "market-other": "Market Signals · Other editions",
    "studio-guide": "AI Decision Studio · Handbook",
    "studio-map": "AI Decision Studio · Decision map",
    "studio-report": "AI Decision Studio · Reports",
}


def advisory_visit_rows(pages):
    rows = []
    for row in pages:
        slug = str(row.get("Slug") or "").strip().lower().replace("_", "-").replace("/", "-")
        if slug not in PAGES and not slug.startswith("advisory-"):
            continue
        if int(row.get("Views") or 0) > 0:
            label = PAGES.get(slug) or slug[9:].replace("-", " ").title()
            rows.append({**row, "Content": label})
    return sorted(rows, key=lambda row: (-int(row["Views"]), row["Content"]))


def activity_rows(report):
    """Keep downloads independent from page traffic, including download-only periods."""
    entries, documents = [], {}
    for row in report["activity"]:
        item, kind, n = row["item"], row["kind"], int(row["n"])
        if n <= 0:
            continue
        if kind == "open" and item in WORKSPACES:
            entries.append({"Content": WORKSPACES[item], "Views": n})
        elif kind in ("preview", "full") and item in DOCUMENTS:
            documents.setdefault(item, {"title": DOCUMENTS[item]})[kind] = n
    return {"entries": entries, "documents": list(documents.values())}


def record_activity(kind, item, token=None):
    """Best effort. Never submit case details, member IDs or file names."""
    try:
        from site_cms import _request_json, _rest_url
        _request_json("POST", _rest_url("rpc/careersite_advisory_record_v1"),
                      token=token, payload={"p_kind": kind, "p_item": item}, timeout=3)
    except (RuntimeError, ValueError, TimeoutError, OSError, ImportError):
        logging.getLogger(__name__).warning("Advisory activity could not be recorded.")


def record_workspace(view, session, state):
    # Widget reruns within the same service are not new visits.
    key = "_analytics_advisory_workspace"
    if view in WORKSPACES and state.get(key) != view:
        state[key] = view
        record_activity("open", view, session.get("access_token"))


def record_pdf(item, flag=None):
    """Streamlit callback. Preserve the existing scorecard feedback trigger."""
    import streamlit as st
    if flag:
        st.session_state[flag] = True
    token = (st.session_state.get("reader_native_session") or {}).get("access_token")
    record_activity("preview" if item == "market-demo" else "full", item, token)

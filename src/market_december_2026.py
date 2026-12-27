"""Member-only paired research. Never source downloads from a public file path."""
import base64
import hashlib
from html import escape
from urllib.parse import urlsplit

SLUG = "sweden-ai-data-market-review-2026-12"
VERSION = "3.0.0"
PDF_SHA = {
    "executive": "e5fb126f1f9f34756826f5adbd7719ffe15d1b5838f75e45b0dce9c1bd39eccb",
    "jobseeker": "4be0045530ce5aed0bdac56550c21fcda6ab7d110a0e22367620cbfbcc95d79e",
}


def validate_pair(data, snapshot):
    if (snapshot.get("archive_kind") != "published_edition"
            or snapshot.get("edition_slug") != SLUG or data.get("edition_slug") != SLUG
            or data.get("version") != VERSION or data.get("issue_date") != "2026-12-27"):
        raise ValueError("Wrong edition")
    codes = [p["code"] for p in snapshot["observations"]]
    briefs = [b["slug"] for b in snapshot["interpretations"]]
    if (len(set(codes)) != 53 or len(codes) != 53 or codes != data["evidence_codes"]
            or len(set(briefs)) != 5 or briefs != data["brief_slugs"]
            or {s["id"] for s in data["source_register"]} != {f"S{i:02}" for i in range(1,10)}
            or set(data["readers"]) != set(PDF_SHA)):
        raise ValueError("Incomplete December research")
    downloads = {}
    for key, expected in PDF_SHA.items():
        doc = data["readers"][key]
        raw = base64.b64decode(doc["pdf"], validate=True)
        sections = doc["sections"]
        if (hashlib.sha256(raw).hexdigest() != expected or doc["sha256"] != expected
                or len(sections) != 12 or doc["pages"] != 13
                or any(not s["title"] or not s["parts"] for s in sections)):
            raise ValueError("Incomplete reading edition")
        for section in sections:
            for part in section["parts"]:
                if "link" in part and urlsplit(part["url"]).scheme != "https":
                    raise ValueError("Invalid source link")
        downloads[key] = raw
    if data["readers"]["executive"]["sections"][-3:] != data["readers"]["jobseeker"]["sections"][-3:]:
        raise ValueError("Inconsistent appendices")
    return downloads


def load_pair(token, snapshot):
    if not token:
        raise PermissionError("Verified membership required")
    from site_cms import _request_json, _rest_url
    result = _request_json("GET", _rest_url(
        "portfolio_market_signal_editorial_v2?select=analysis&edition_slug=eq."
        + SLUG + "&is_published=eq.true&analysis_version=eq." + VERSION + "&limit=1"
    ), token=token, timeout=18)
    if not isinstance(result, list) or len(result) != 1:
        raise ValueError("Published pair unavailable")
    data = result[0]["analysis"]
    return data["readers"], validate_pair(data, snapshot)


def render_pair(token, snapshot, record_event):
    import streamlit as st
    try:
        readers, downloads = load_pair(token, snapshot)
    except (ValueError, KeyError, TypeError, AttributeError, OSError, RuntimeError):
        st.error("Both December editions could not be verified. Please reopen the research library.")
        return
    pref = str(st.query_params.get("perspective", "executive")).lower()
    if pref not in PDF_SHA:
        pref = "executive"
    st.caption("Sweden  ·  27 December 2026  ·  Jair Ribeiro")
    key = st.radio("Choose your edition", list(PDF_SHA), horizontal=True,
                   index=list(PDF_SHA).index(pref), key="market_dec_26_" + pref,
                   format_func=lambda k: k.title() + " Edition")
    reading = readers[key]
    st.download_button("Download the " + key.title() + " Edition · 13 pages",
                       data=downloads[key], mime="application/pdf",
                       file_name="Market_Signals_December_2026_" + key.title() + ".pdf",
                       key="dec_26_download_" + key, on_click=record_event,
                       args=(token, "pdf_review", key, SLUG))
    st.caption("The two reports share 53 observations and nine sources. Each opens with a signed summary.")
    for page, section in enumerate(reading["sections"], 2):
        with st.expander(f"{page:02}  ·  " + section["title"], expanded=page == 2):
            for part in section["parts"]:
                if "p" in part:
                    st.write(part["p"])
                elif "heading" in part:
                    st.markdown("**" + part["heading"] + "**")
                elif "table" in part:
                    table = part["table"]
                    # Wrap prose in cells and allow sideways scrolling on a phone.
                    rows = []
                    for i, row in enumerate(table):
                        tag = "th" if i == 0 else "td"
                        cells = "".join(
                            f'<{tag} style="padding:10px;vertical-align:top;white-space:normal">'
                            + escape(x) + f"</{tag}>" for x in row
                        )
                        rows.append("<tr>" + cells + "</tr>")
                    st.html('<div style="overflow-x:auto"><table style="width:100%;min-width:420px">'
                            + "".join(rows) + "</table></div>")
                elif "link" in part:
                    st.link_button(part["link"], part["url"])

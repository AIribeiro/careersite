"""Responsive executive cards that fit the actual reporting content.

Cards with no ranking/chart remain compact; cards with data expand only as
needed. Dynamic labels and article titles are HTML-escaped.
"""
from __future__ import annotations

from html import escape


_CARD_STYLES = """
<style>
.pv-grid-wrap {width:100%;container-type:inline-size}\n.pv-grid, .pv-grid * {box-sizing:border-box}
.pv-grid {
  display:grid;
  grid-template-columns:repeat(6,minmax(0,1fr));
  align-items:start;
  gap:10px;
  margin:10px 0 8px;
  font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
  color:#172339;
}
/* Six tracks let a final pair share the row when five groups are active. */
@container (width > 1150px) {
.pv-grid > .pv-card {grid-column:span 2}
.pv-grid > .pv-card:only-child {grid-column:1 / -1}
.pv-grid[data-count="2"] > .pv-card,
.pv-grid[data-count="4"] > .pv-card,
.pv-grid[data-count="5"] > .pv-card:nth-last-child(-n+2) {grid-column:span 3}
}
.pv-card {
  display:flex;
  flex-direction:column;
  min-width:0;
  height:auto;
  min-height:0;
  padding:15px 14px 13px;
  background:linear-gradient(162deg,#ffffff 0%,#fbfaf7 100%);
  border:1px solid #dddfe2;
  border-radius:13px;
  box-shadow:0 4px 15px rgba(14,31,50,.035);
}
.pv-card__header {padding-bottom:10px;border-bottom:1px solid #e5e7e9}
.pv-card__eyebrow {
  display:block;margin:0 0 5px;
  color:#a25d39;font-size:10px;font-weight:800;
  letter-spacing:.12em;text-transform:uppercase;
}
.pv-card__title {margin:0;font-size:17px;line-height:1.2;letter-spacing:-.025em;font-weight:720;color:#15243b}
.pv-card__metric {padding:12px 0 10px;border-bottom:1px solid #e5e7e9}
.pv-card__metric-label {font-size:11px;font-weight:700;color:#687588;letter-spacing:.035em}
.pv-card__value {
  display:block;margin-top:7px;font-size:clamp(30px,2.7vw,39px);
  line-height:1;font-weight:750;letter-spacing:-.055em;
  font-variant-numeric:tabular-nums lining-nums;color:#12223a;
}
.pv-card__lifetime {display:block;margin-top:8px;font-size:11px;line-height:1.4;color:#687588;overflow-wrap:break-word}
.pv-card__activity {
  display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);
  padding:11px 0;gap:9px;align-items:start;
  border-bottom:1px solid #e5e7e9;
}
.pv-card__activity-block {min-width:0}
.pv-card__activity-number {
  display:block;font-size:17px;line-height:1.1;
  letter-spacing:-.03em;font-weight:740;font-variant-numeric:tabular-nums;
}
.pv-card__activity-label {display:block;margin-top:3px;font-size:10px;line-height:1.35;color:#657286}
.pv-card__downloads {padding:11px 0;border-bottom:1px solid #e5e7e9}
.pv-card__downloads .pv-card__ranking-title {margin:0 0 8px}
.pv-card__download-kpis {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}
.pv-card__download-kpis .pv-card__lifetime {margin-top:4px}
.pv-card__download-note {margin:7px 0 0;color:#657286;font-size:10px;line-height:1.35}
.pv-advisory-files {margin:10px 0;padding:0 14px;background:#fffdfa;border-left:3px solid #a25d39;color:#172339}
.pv-advisory-files .pv-card__downloads {border-bottom:0}
.pv-advisory-files .pv-card__download-kpis,.pv-card--advisory .pv-card__download-kpis {
  grid-template-columns:repeat(auto-fit,minmax(min(100%,108px),1fr))
}
.pv-advisory-files .pv-card__download-kpis>div,.pv-card--advisory .pv-card__download-kpis>div {
  background:#edf2f6;border-radius:6px;padding:8px 10px
}
.pv-advisory-files .pv-card__activity-label,.pv-card--advisory .pv-card__download-kpis .pv-card__activity-label {
  font-size:11px;color:#42566e;font-weight:600
}
.pv-advisory-files .pv-card__pdf-list,.pv-card--advisory .pv-card__pdf-list {font-size:12px}
.pv-advisory-files .pv-card__pdf-list li>span:last-child,.pv-card--advisory .pv-card__pdf-list li>span:last-child {flex-wrap:wrap}
.pv-card--advisory .pv-card__item-name {white-space:normal;overflow-wrap:anywhere}
.pv-card__pdf-list {list-style:none;padding:0;margin:9px 0 0;font-size:11px;line-height:1.45;color:#526077}
.pv-card__pdf-list li {display:flex;align-items:baseline;justify-content:space-between;gap:4px 10px;flex-wrap:wrap;padding:5px 0}
.pv-card__pdf-list li+li {border-top:1px solid #eef0f3}
.pv-card__pdf-list li>span:last-child {display:flex;gap:10px;margin-left:auto}
.pv-card__pdf-count {white-space:nowrap;font-variant-numeric:tabular-nums}
.pv-card__pdf-count strong {color:#273b54}
.pv-card__ranking {display:flex;flex-direction:column;min-width:0;padding-top:12px}
.pv-card__ranking-title {
  margin:0 0 10px;font-weight:720;
  font-size:13px;line-height:1.35;color:#15243b;
}
.pv-card__list {display:grid;grid-auto-rows:max-content;gap:9px;padding:0;margin:0;list-style:none}
.pv-card__item {min-width:0;display:flex;flex-direction:column;justify-content:flex-start}
.pv-card__item-head {display:flex;min-width:0;gap:7px;justify-content:space-between;align-items:baseline}
.pv-card__item-name {
  display:block;min-width:0;overflow:hidden;white-space:nowrap;
  text-overflow:ellipsis;font-size:11px;line-height:1.45;color:#526077;
}
.pv-card__item-count {flex:none;font-size:11px;font-weight:750;color:#273b54;font-variant-numeric:tabular-nums}
.pv-card__bar {display:block;height:4px;overflow:hidden;background:#e9edf1;border-radius:10px;margin-top:4px}
.pv-card__fill {display:block;height:100%;background:linear-gradient(90deg,#263f63,#447fa6);border-radius:10px}
.pv-card__empty {margin:10px 0 0;font-size:11px;line-height:1.45;color:#657286}
.pv-card--compact:not(:has(.pv-card__downloads)) .pv-card__activity {border-bottom:0;padding-bottom:0}
@container(max-width:1150px) {
  .pv-grid {grid-template-columns:repeat(2,minmax(0,1fr))}
  .pv-grid > .pv-card:last-child:nth-child(odd) {grid-column:1 / -1}
  .pv-card__value {font-size:38px}
}
@container(max-width:580px) {
  .pv-grid {grid-template-columns:minmax(0,1fr)}
  .pv-card {padding:15px 14px}
  .pv-card__value {font-size:38px}
}
@media(prefers-reduced-motion:reduce) {.pv-card__fill {transition:none}}
</style>
"""


def _formatted(value: int | None) -> str:
    return "—" if value is None else f"{max(0, int(value)):,}"


def lifetime_comparison(selected: int | None, total: int | None,
                        unit: str = "views") -> str:
    """Period-to-lifetime share using comparable view counts only.

    Zero/missing totals have no defined percentage. If the cached lifetime
    snapshot lags the current period, don't report an impossible share.
    """
    if total is None:
        return "Lifetime unavailable"
    total = max(0, int(total))
    if selected is None:
        return f"Lifetime · {total:,} {unit} (period unavailable)"
    selected = max(0, int(selected))
    label = f"{selected:,} of {total:,} lifetime {unit}"
    if total == 0:
        return f"{label} (share unavailable)"
    if selected > total:
        return f"{label} (share updating)"
    percent = selected * 100 / total
    if 0 < percent < 0.005:
        share = "<0.01%"
    else:
        share = f"{percent:.2f}".rstrip("0").rstrip(".") + "%"
    return f"{label} ({share} of total)"


def _ranked_items(rows: list[dict], *, available: bool, limit: int | None = 5) -> str:
    if not available:
        return '<li class="pv-card__empty">Content classification is temporarily unavailable.</li>'
    top = rows[:limit]
    if not top:
        return '<li class="pv-card__empty">No recorded views in this reporting period.</li>'
    peak = max(int(row.get("Views") or 0) for row in top) or 1
    items = []
    for row in top:
        count = max(0, int(row.get("Views") or 0))
        title = escape(str(row.get("Content") or "Untitled"), quote=True)
        width = min(100, max(0, 100 * count / peak))
        items.append(
            '<li class="pv-card__item">'
            '<div class="pv-card__item-head">'
            f'<span class="pv-card__item-name" title="{title}">{title}</span>'
            f'<span class="pv-card__item-count">{count:,}</span>'
            '</div>'
            f'<span class="pv-card__bar" aria-hidden="true"><span class="pv-card__fill" style="width:{width:.1f}%"></span></span>'
            '</li>'
        )
    return "".join(items)


def _pdf_rows(rows: list[dict], label: str) -> str:
    parts = []
    for row in rows:
        counts = "".join(
            f'<span class="pv-card__pdf-count">{name} <strong>{row[key]:,}</strong></span>'
            for key, name in (("preview", "Preview"), ("full", "Full"))
            if (row.get(key) or 0) > 0
        )
        if counts:
            parts.append(f'<li><span>{escape(row["title"])}</span><span>{counts}</span></li>')
    if not parts:
        return ""
    return f'<ul class="pv-card__pdf-list" aria-label="{escape(label)}">' + "".join(parts) + '</ul>'


def _advisory_downloads(documents: list[dict], period: str) -> str:
    """One breakdown for the Advisory card and for direct downloads without visits."""
    active = [row for row in documents if row.get("preview", 0) > 0 or row.get("full", 0) > 0]
    if not active:
        return ""
    active.sort(key=lambda r: (-(r.get("preview", 0) + r.get("full", 0)), r["title"]))
    totals = []
    for key, label in (("preview", "Preview downloads"), ("full", "Full downloads")):
        total = sum(row.get(key, 0) for row in active)
        if total > 0:
            totals.append(f'<div><strong class="pv-card__activity-number">{total:,}</strong>'
                          f'<span class="pv-card__activity-label">{label}</span></div>')
    return (
        '<div class="pv-card__downloads">'
        f'<h4 class="pv-card__ranking-title">Advisory PDF downloads · {escape(period)}</h4>'
        '<div class="pv-card__download-kpis">' + "".join(totals) + '</div>'
        + _pdf_rows(active, "Downloads by service and edition") + '</div>'
    )


def _advisory_markup(data: dict | None, period: str, *, has_visits: bool) -> str:
    if data is None:
        return '<p class="pv-card__empty">Workspace and download reporting temporarily unavailable.</p>'
    downloads = _advisory_downloads(data["documents"], period)
    parts = [downloads]
    if has_visits and not downloads:
        parts.append('<p class="pv-card__empty">No preview or full downloads recorded for this period.</p>')
    if data["entries"]:
        parts.append('<div class="pv-card__downloads"><h4 class="pv-card__ranking-title">Member workspace opens</h4>'
                     '<ol class="pv-card__list">' + _ranked_items(data["entries"], available=True, limit=None)
                     + '</ol></div>')
    return "".join(parts)


def _download_markup(data: dict | None) -> str:
    """Optional download measures; never add them to the view totals."""
    if data is None:
        return ('<div class="pv-card__downloads"><h4 class="pv-card__ranking-title">PDF downloads</h4>'
                '<p class="pv-card__download-note">Download reporting temporarily unavailable.</p></div>')
    if not (data.get("preview") or data.get("full")):
        return ""
    parts = ['<div class="pv-card__downloads"><h4 class="pv-card__ranking-title">PDF downloads</h4>'
             '<div class="pv-card__download-kpis">']
    for key, label in (("preview", "Preview downloads"), ("full", "Full downloads")):
        if not data.get(key):
            continue
        parts.append(
            '<div class="pv-card__activity-block">'
            f'<strong class="pv-card__activity-number">{_formatted(data.get(key))}</strong>'
            f'<span class="pv-card__activity-label">{label}</span>'
            f'<span class="pv-card__lifetime">{_formatted(data.get(key + "_lifetime"))} lifetime</span></div>'
        )
    parts.append('</div>')
    active = [r for r in data["rows"] if (r.get("preview") or 0) + r["full"] > 0]
    active.sort(key=lambda r: (-((r.get("preview") or 0) + r["full"]), r["title"]))
    parts.append(_pdf_rows(active, "Downloads by volume"))
    since = escape(str(data["preview_since"]))
    note = (f"Preview tracking began {since}; period predates tracking."
            if data["preview"] is None else f"Previews tracked since {since}.")
    if data.get("preview_partial_period"):
        note += " Partial preview coverage for this period."
    parts.append(f'<p class="pv-card__download-note">{note}</p></div>')
    return "".join(parts)


def _card(spec: dict, index: int) -> str:
    available = bool(spec.get("available", True))
    primary_value = spec["views"] if available else None
    primary = _formatted(primary_value)
    lifetime_line = escape(lifetime_comparison(
        primary_value,
        spec.get("lifetime") if available else None,
        str(spec.get("lifetime_unit", "views")),
    ))
    sessions = _formatted(spec.get("sessions") if available else None)
    items = _formatted(spec.get("items") if available else None)
    if available and spec.get("total_items") is not None:
        items = f'{items} of {_formatted(spec["total_items"])}'
    title = escape(str(spec["title"]))
    category = escape(str(spec["category"]))
    measure = escape(str(spec["measure"]))
    period = escape(str(spec.get("period_label", "selected period")))
    unit = escape(str(spec["item_unit"]))
    sessions_label = escape(str(spec.get("sessions_label", "recorded sessions")))
    rank_title = escape(str(spec["rank_title"]))
    rows = spec.get("rows") or []
    advisory = "advisory_activity" in spec
    if advisory:
        rows = [r for r in rows if int(r.get("Views") or 0) > 0]
    limit = None if advisory else 5
    has_graphics = available and bool(rows)
    compact_class = "" if has_graphics else " pv-card--compact"
    ranking_markup = (
        '<div class="pv-card__ranking">'
        f'<h4 class="pv-card__ranking-title">{rank_title}</h4>'
        f'<ol class="pv-card__list">{_ranked_items(rows, available=True, limit=limit)}</ol>'
        '</div>'
    ) if has_graphics else (
        '<p class="pv-card__empty">'
        + ("No recorded views in this reporting period."
           if available else "Content classification is temporarily unavailable.")
        + '</p>'
    )
    download_markup = _download_markup(spec["download_stats"]) if "download_stats" in spec else ""
    if advisory:
        compact_class += " pv-card--advisory"
        download_markup = _advisory_markup(spec["advisory_activity"], str(spec.get("period_label", "selected period")),
                                            has_visits=bool(rows))
        if not rows:
            ranking_markup = "" if download_markup else '<p class="pv-card__empty">No activity in this period.</p>'
    session_block = (
        f'<div class="pv-card__activity-block"><strong class="pv-card__activity-number">{sessions}</strong>'
        f'<span class="pv-card__activity-label">{sessions_label}</span></div>'
    ) if not advisory or spec.get("sessions") else ""
    metrics = (
        f'<strong class="pv-card__value">{primary}</strong>'
        f'<span class="pv-card__lifetime">{lifetime_line}</span>'
    )
    activity = (
        f'<div class="pv-card__activity">{session_block}'
        f'<div class="pv-card__activity-block"><strong class="pv-card__activity-number">{items}</strong>'
        f'<span class="pv-card__activity-label">{unit}</span></div>'
        '</div>'
    )
    if advisory and not rows:
        measure = "Advisory activity"
        metrics = activity = ""
    return (
        f'<section class="pv-card{compact_class}" aria-label="{title} analytics">'
        '<header class="pv-card__header">'
        f'<span class="pv-card__eyebrow">{index:02d} / {category}</span>'
        f'<h3 class="pv-card__title">{title}</h3>'
        '</header>'
        '<div class="pv-card__metric">'
        f'<span class="pv-card__metric-label">{measure} · {period}</span>'
        f'{metrics}</div>{activity}{download_markup}{ranking_markup}'
        '</section>'
    )


def portfolio_metric_grid(cards: list[dict]) -> str:
    """Only visits in the chosen period qualify a group for the overview."""
    active = [card for card in cards if card.get("available", True)
              and int(card.get("views") or 0) > 0]
    # A direct link or a still-open workspace can generate a download
    # without a new page view. Keep the visit grid and its numbering intact.
    strip = ""
    for card in cards:
        if "advisory_activity" not in card or card in active:
            continue
        data = card["advisory_activity"]
        if data is None:
            strip = '<p role="status">Advisory download reporting temporarily unavailable.</p>'
        else:
            files = _advisory_downloads(data["documents"], str(card.get("period_label", "selected period")))
            if files:
                strip = '<aside class="pv-advisory-files" aria-label="Advisory downloads">' + files + '</aside>'
    if not active:
        if any(not card.get("available", True) or card.get("views") is None for card in cards):
            message = '<p role="status">Visit data is incomplete for this reporting period.</p>'
        else:
            message = '<p role="status">No visits recorded for this reporting period.</p>'
        return message + (_CARD_STYLES + strip if strip else "")
    return (
        _CARD_STYLES
        + f'<div class="pv-grid-wrap"><div class="pv-grid" data-count="{len(active)}" '
        'aria-label="Portfolio readership overview">'
        + "".join(_card(card, index) for index, card in enumerate(active, 1))
        + '</div></div>' + strip
    )

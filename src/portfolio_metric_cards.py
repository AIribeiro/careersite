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
  grid-template-columns:repeat(var(--pv-grid-columns,5),minmax(0,1fr));
  align-items:start;
  gap:10px;
  margin:10px 0 8px;
  font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
  color:#172339;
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
.pv-card__download-rows {display:grid;grid-template-columns:minmax(0,1fr) 44px 40px;gap:6px 6px;margin-top:10px;align-items:baseline;color:#526077;font-size:10px;line-height:1.4}
.pv-card__download-rows span:not(:first-child) {min-width:0;overflow-wrap:break-word}
.pv-card__download-column {text-align:right;font-size:9px;font-weight:700;color:#687588}
.pv-card__download-count {text-align:right;font-weight:730;font-variant-numeric:tabular-nums;color:#273b54}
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
  .pv-grid {grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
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


def _ranked_items(rows: list[dict], *, available: bool) -> str:
    if not available:
        return '<li class="pv-card__empty">Content classification is temporarily unavailable.</li>'
    top = rows[:5]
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


def _download_markup(data: dict | None) -> str:
    """Optional download measures; never add them to the view totals."""
    if data is None:
        return ('<div class="pv-card__downloads"><h4 class="pv-card__ranking-title">PDF downloads</h4>'
                '<p class="pv-card__download-note">Download reporting temporarily unavailable.</p></div>')
    parts = ['<div class="pv-card__downloads"><h4 class="pv-card__ranking-title">PDF downloads</h4>'
             '<div class="pv-card__download-kpis">']
    for key, label in (("preview", "Preview downloads"), ("full", "Full downloads")):
        parts.append(
            '<div class="pv-card__activity-block">'
            f'<strong class="pv-card__activity-number">{_formatted(data.get(key))}</strong>'
            f'<span class="pv-card__activity-label">{label}</span>'
            f'<span class="pv-card__lifetime">{_formatted(data.get(key + "_lifetime"))} lifetime</span></div>'
        )
    parts.append('</div>')
    active = [r for r in data["rows"] if (r.get("preview") or 0) + r["full"] > 0]
    active.sort(key=lambda r: (-((r.get("preview") or 0) + r["full"]), r["title"]))
    if active:
        parts.append('<div class="pv-card__download-rows" aria-label="Downloads by volume">'
                     '<span>Volume</span><strong class="pv-card__download-column">Preview</strong>'
                     '<strong class="pv-card__download-column">Full</strong>')
        for row in active:
            title = escape(row["title"], quote=True)
            parts.append(
                f'<span title="{title}">{title}</span>'
                f'<strong class="pv-card__download-count">{_formatted(row.get("preview"))}</strong>'
                f'<strong class="pv-card__download-count">{_formatted(row["full"])}</strong>'
            )
        parts.append('</div>')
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
    has_graphics = available and bool(rows)
    compact_class = "" if has_graphics else " pv-card--compact"
    ranking_markup = (
        '<div class="pv-card__ranking">'
        f'<h4 class="pv-card__ranking-title">{rank_title}</h4>'
        f'<ol class="pv-card__list">{_ranked_items(rows, available=True)}</ol>'
        '</div>'
    ) if has_graphics else (
        '<p class="pv-card__empty">'
        + ("No recorded views in this reporting period."
           if available else "Content classification is temporarily unavailable.")
        + '</p>'
    )
    download_markup = _download_markup(spec["download_stats"]) if "download_stats" in spec else ""
    return (
        f'<section class="pv-card{compact_class}" aria-label="{title} analytics">'
        '<header class="pv-card__header">'
        f'<span class="pv-card__eyebrow">{index:02d} / {category}</span>'
        f'<h3 class="pv-card__title">{title}</h3>'
        '</header>'
        '<div class="pv-card__metric">'
        f'<span class="pv-card__metric-label">{measure} · {period}</span>'
        f'<strong class="pv-card__value">{primary}</strong>'
        f'<span class="pv-card__lifetime">{lifetime_line}</span>'
        '</div>'
        '<div class="pv-card__activity">'
        f'<div class="pv-card__activity-block"><strong class="pv-card__activity-number">{sessions}</strong>'
        f'<span class="pv-card__activity-label">{sessions_label}</span></div>'
        f'<div class="pv-card__activity-block"><strong class="pv-card__activity-number">{items}</strong>'
        f'<span class="pv-card__activity-label">{unit}</span></div>'
        '</div>'
        f'{download_markup}{ranking_markup}'
        '</section>'
    )


def portfolio_metric_grid(cards: list[dict]) -> str:
    """Build content-sized cards without placeholder rows or forced heights."""
    if len(cards) not in (4, 5, 6):
        raise ValueError("The portfolio overview requires four, five or six metric groups.")
    columns = 3 if len(cards) == 6 else len(cards)
    return _CARD_STYLES + '<div class="pv-grid-wrap"><div class="pv-grid" style="--pv-grid-columns:' + str(columns) + '" aria-label="Portfolio readership overview">' + (
        "".join(_card(spec, index) for index, spec in enumerate(cards, 1))
    ) + '</div></div>'

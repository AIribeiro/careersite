"""Keep the public career renderers and route registry on one deployed revision."""
from __future__ import annotations

import importlib
from pathlib import Path
import sys
from threading import RLock

# Dependencies precede consumers that import their symbols directly.
_MODULES = (
    "advisory_analytics", "portfolio_metric_cards", "page_public_portfolio_overview",
    "market_preview_delivery", "market_signals_publications", "work_value_handbook", "page_work_value_member",
    "page_work_value_followthrough", "page_advisory_market_demo", "page_advisory_market_signals",
    "page_advisory_investment", "page_advisory_leadership_workshop", "page_advisory_rollout",
    "page_advisory_scorecard_decision_ui", "page_advisory_scorecard_experience",
    "page_advisory_portal",
    "site_journey", "site_components", "about_next_navigation",
    "site_portfolio_continuation", "portfolio_operating_evidence",
    "home_employer_strip", "page_certifications", "page_presence",
    "about_recommendations", "page_impact", "page_about", "page_welcome",
    "site_reader_navigation", "site_native_shell", "site_reader_shell",
    "page_home", "page_cv_downloads",
    "page_ai_data_governance", "page_handbooks", "page_public_services",
    "page_work_value_loop", "thinking_advisory", "thinking_dynamic_order",
    "thinking_weekly_brief", "weekly_ai_reader_access", "thinking_collection_catalogs",
    "thinking_landing", "page_thinking", "site_meta",
)
_ROOT = Path(__file__).resolve().parent
_helper_stat = Path(__file__).stat()
HELPER_SOURCE_REVISION = (_helper_stat.st_mtime_ns, _helper_stat.st_size)
_LOCK = RLock()
_revision = None


def _source_revision():
    paths = [_ROOT / (name + ".py") for name in _MODULES]
    paths.append(_ROOT / "site_journey.css")
    paths.append(_ROOT.parent / "data/market_signals_publication_history.json")
    return tuple((stat.st_mtime_ns, stat.st_size) for stat in
                 (path.stat() for path in paths))


def refresh_journey_modules():
    """Refresh cached route definitions before their renderers on a warm deploy.

    Streamlit can retain imported modules across script reruns. A new renderer
    must never be paired with an older LABEL/URL/CHAPTERS registry.
    """
    global _revision
    with _LOCK:
        current = _source_revision()
        if current == _revision:
            return False
        importlib.invalidate_caches()
        for name in _MODULES:
            module = sys.modules.get(name)
            if module is not None:
                importlib.reload(module)
        _revision = current
        return True

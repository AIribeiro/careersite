"""Keep the lightweight career renderers on the same release during warm reruns."""
from __future__ import annotations

import importlib
import sys
from pathlib import Path
from threading import RLock

# Reload the route registry before modules which import its functions/constants.
MODULES = (
    "site_journey", "site_components", "about_next_navigation",
    "site_portfolio_continuation", "portfolio_operating_evidence",
    "about_recommendations", "page_impact", "page_about", "page_home",
    "page_welcome", "site_reader_navigation", "page_cv_downloads",
)
_ROOT = Path(__file__).resolve().parent
_LOCK = RLock()
_previous = None
_registry = None


def _revision():
    return tuple(
        (path.stat().st_mtime_ns, path.stat().st_size)
        for path in (_ROOT / name for name in
                     (*(module + ".py" for module in MODULES), "site_journey.css"))
    )


def refresh_journey_release():
    """Refresh cached renderers once per deployment, not once per request."""
    global _previous, _registry
    with _LOCK:
        revision = _revision()
        registry = sys.modules.get("site_journey")
        if revision == _previous and registry is _registry:
            return False
        importlib.invalidate_caches()
        for name in MODULES:
            module = sys.modules.get(name)
            if module is not None:
                importlib.reload(module)
        _registry = importlib.import_module("site_journey")
        _previous = revision
        return True

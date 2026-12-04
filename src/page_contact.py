"""Compatibility entrypoint: Contact and CV now share one editorial renderer."""
from __future__ import annotations

def contact() -> str:
    from page_cv_downloads import cv_downloads
    return cv_downloads()

"""Contextual CV conversion links."""
from pathlib import Path
import re
ROOT = Path(__file__).resolve().parents[1]
def source(name):
    return (ROOT / "src" / name).read_text(encoding="utf-8")
def test_priority_cv_routes_and_assets():
    for name in ("page_home.py", "page_impact.py", "page_about.py", "page_contact.py", "page_ai_data_governance.py", "page_welcome.py"):
        assert 'href="?page=cv"' in source(name), name
    for name, event in (("page_impact.py", "cv_download_leadership_perspective_impact"), ("page_welcome.py", "cv_download_leadership_perspective_welcome")):
        html = source(name)
        assert f'data-hq-event="{event}"' in html
        assert 'href="app/static/Jair_Ribeiro_CV_Leadership_Perspective.pdf" download="Jair_Ribeiro_CV_Leadership_Perspective.pdf"' in html
    for filename in ("Jair_Ribeiro_CV.pdf", "Jair_Ribeiro_CV_ATS.pdf", "Jair_Ribeiro_CV_Leadership_Perspective.pdf"):
        assert (ROOT / "static" / filename).read_bytes().startswith(b"%PDF-")
    assert 'href="#cv-downloads"' in source("page_cv_downloads.py")
    assert 'id="cv-downloads"' in source("page_cv_downloads.py")
def test_navigation_is_not_counted_as_download():
    analytics = source("site_analytics.py")
    assert "if (raw.startsWith('cv_download'))" in analytics
    assert "cv_choices|welcome_cv" in analytics
    assert 'a[data-hq-event^="cv_choices"]' in analytics
    for page in ("page_impact.py", "page_home.py", "page_about.py", "page_contact.py", "page_welcome.py", "page_ai_data_governance.py"):
        assert not re.search(r'href="\?page=cv"[^>]+data-hq-event="cv_download', source(page)), page


def test_contact_cv_has_three_differentiated_downloads_and_priority_placement():
    page = source("page_contact.py")
    assert 'id="contact-cv"' in page
    assert 'href="#contact-cv"' in page
    assert 'data-analytics-section="contact-cv-formats"' in page
    assert page.index('{contact_cv_section()}') < page.index('Where my experience fits')
    for title, audience in (
        ("Leadership Perspective CV", "Leadership proposition"),
        ("Executive CV", "Executive assessment"),
        ("Recruitment-ready CV", "Formal recruitment"),
    ):
        assert title in page and audience in page
    assert 'event = f"cv_download_{key}_contact"' in page
    assert 'download="{escape(filename, quote=True)}"' in page
    assert 'contact-cv-card--featured' in page
    assert 'href="?page=cv"' in page
    assert 'grid-template-columns:repeat(3,minmax(0,1fr))' in page
    assert 'grid-template-columns:1fr' in page

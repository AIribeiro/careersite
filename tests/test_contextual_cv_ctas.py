"""Contextual CV conversion links and the unified Contact & CV page."""
from pathlib import Path
import re
ROOT = Path(__file__).resolve().parents[1]
def source(name):
    return (ROOT / "src" / name).read_text(encoding="utf-8")

def test_priority_cv_routes_and_assets():
    for name in ("page_home.py", "page_impact.py", "page_about.py", "page_ai_data_governance.py", "page_welcome.py"):
        assert 'href="?page=cv"' in source(name), name
    for name, event in (("page_impact.py", "cv_download_leadership_perspective_impact"), ("page_welcome.py", "cv_download_leadership_perspective_welcome")):
        html = source(name)
        assert f'data-hq-event="{event}"' in html
        assert 'href="app/static/Jair_Ribeiro_CV_Leadership_Perspective.pdf" download="Jair_Ribeiro_CV_Leadership_Perspective.pdf"' in html
    for filename in ("Jair_Ribeiro_CV.pdf", "Jair_Ribeiro_CV_ATS.pdf", "Jair_Ribeiro_CV_Leadership_Perspective.pdf"):
        assert (ROOT / "static" / filename).read_bytes().startswith(b"%PDF-")

def test_navigation_is_not_counted_as_download():
    analytics = source("site_analytics.py")
    assert "if (raw.startsWith('cv_download'))" in analytics
    assert "cv_choices|welcome_cv" in analytics
    for page in ("page_impact.py", "page_home.py", "page_about.py", "page_welcome.py", "page_ai_data_governance.py"):
        assert not re.search(r'href="\?page=cv"[^>]+data-hq-event="cv_download', source(page)), page

def test_both_entrypoints_render_one_document():
    from page_contact import contact
    from page_cv_downloads import cv_downloads
    from site_portfolio_continuation import inject_portfolio_continuation
    document = cv_downloads()
    assert contact() == document
    assert document.count('id="cv-downloads"') == 1
    assert document.count('id="contact-pathways"') == 1
    assert document.count('id="cv-editorial"') == 1
    assert document.index('id="cv-downloads"') < document.index('The value I')
    assert document.index('Credentials &amp;') < document.index('id="career-fit"') < document.index('id="contact-pathways"')
    assert 'href="#cv-downloads"' in document and 'href="#contact-pathways"' in document
    assert 'href="?page=cv"' not in document.split('</main>', 1)[0]
    assert len(re.findall(r'data-hq-event="cv_download_[^"]+_contact"', document)) == 3
    assert document.count('download="Jair_Ribeiro_CV') == 3
    assert inject_portfolio_continuation(document, "contact") == document
    main = (ROOT / "main.py").read_text(encoding="utf-8")
    assert 'if PAGE == "cv":\n    PAGE = "contact"' in main
    assert 'elif PAGE == "cv":' not in main

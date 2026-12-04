"""Contact routes share the portfolio's native design system."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def test_contact_routes_preserve_exactly_three_actions():
    from page_contact import contact
    page = contact()
    section = page.split('id="contact-pathways"', 1)[1].split('</main>', 1)[0]
    assert section.count('<article class="profile-route">') == 3
    for item in ("Leadership &amp; speaking", "Selective pro-bono advisory", "Free Executive AI Reader Library"):
        assert item in section
    for event in ("contact_personal_route", "contact_advisory_route", "contact_reader_route", "linkedin_contact", "contact_next_about"):
        assert f'data-hq-event="{event}"' in section
    assert page.count('id="contact-pathways"') == 1
    assert page.count('id="career-fit"') == 1

def test_contact_routes_are_responsive_and_scoped():
    source = (ROOT / "src/page_cv_downloads.py").read_text(encoding="utf-8")
    assert '.site #cv-editorial .profile-route-grid' in source
    assert 'grid-template-columns:repeat(3,minmax(0,1fr))' in source
    assert 'grid-template-columns:1fr' in source
    assert '@container cv-profile (max-width:950px)' in source
    assert '@container cv-profile (max-width:599px)' in source
    assert '(max-device-width:599px)' in source
    assert 'container-type:inline-size' in source
    assert 'var(--copper)' in source
    assert 'var(--navy)' in source
    assert 'var(--white)' in source
    assert 'var(--paper)' in source


def test_contact_page_uses_native_fonts_colors_and_buttons_without_imported_styles():
    from page_cv_downloads import cv_downloads
    document = cv_downloads()
    assert "fonts.googleapis.com" not in document
    assert "Fraunces" not in document
    assert "IBM Plex Mono" not in document
    assert "--ink:#1c1814" not in document
    assert "background:var(--navy)" in document
    assert "background:var(--soft)" in document
    assert "Georgia,serif" in document
    assert 'class="btn primary profile-action" href="#cv-downloads"' in document
    assert 'class="btn ghost profile-action" href="#contact-pathways"' in document
    assert 'class="btn dark profile-action"' in document
    assert document.count('id="cv-editorial"') == 1

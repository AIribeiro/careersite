"""Contact routes share the imported CV's editorial design."""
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
    assert '(max-device-width:850px)' in source
    assert 'var(--gold-soft)' in source
    assert 'var(--paper)' in source

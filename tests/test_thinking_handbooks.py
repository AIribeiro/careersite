"""The Handbook catalogue uses real published covers and stable library anchors."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from thinking_handbooks import handbook_collection, VOLUMES, HANDBOOK_COLLECTION_CSS, SERIES_EDITION
from thinking_landing import landing


def test_published_handbooks_render_and_route_to_library():
    section = handbook_collection()
    library = (ROOT / "src" / "page_handbooks.py").read_text(encoding="utf-8")
    assert section.count('id="thinking-handbooks"') == 1
    assert section.count('class="recent-card"') == len(VOLUMES) == 5
    assert section.count('class="handbook-book"') == len(VOLUMES)
    assert section.count('width="864" height="1221"') == len(VOLUMES)
    assert 'aspect-ratio:864/1221' in HANDBOOK_COLLECTION_CSS
    assert 'box-shadow:' in HANDBOOK_COLLECTION_CSS
    assert 'background:transparent' in HANDBOOK_COLLECTION_CSS
    for number, _, cover, anchor, _, _ in VOLUMES:
        assert f'Volume {number}' in section
        assert f'?page=handbooks#handbook-{anchor}' in section
        assert f'id="handbook-{anchor}"' in library
        assert (ROOT / "static" / cover.split("?")[0]).is_file()
    assert section.count(SERIES_EDITION) == len(VOLUMES)
    assert 'annual series' in section
    assert 'href="?page=handbooks"' in section
    assert 'href="?page=thinking#thinking-handbooks"' in landing()


def test_handbooks_survive_actual_cms_article_replacement(monkeypatch):
    import site_cms

    monkeypatch.setattr(site_cms, "fetch_published_articles", lambda: ())
    monkeypatch.setattr(site_cms, "_public_reads_or_none", lambda: {})
    html = site_cms.inject_cms_landing(landing(), listing_page=1)
    assert html.count('id="thinking-handbooks"') == 1
    assert html.count('id="thinking-articles"') == 1
    assert html.index('id="thinking-articles"') < html.index('id="thinking-handbooks"')
    # The source article placeholder nests an upcoming-topics section.
    # After CMS replacement, the Handbook section must remain in the main
    # element and have the same direct parent as all other ranked collections.
    from html.parser import HTMLParser

    class Sections(HTMLParser):
        def __init__(self):
            super().__init__()
            self.stack = []
            self.parents = {}

        def handle_starttag(self, tag, attrs):
            if tag in {"img", "br", "hr", "input", "meta", "link", "source", "wbr"}:
                return
            attrs = dict(attrs)
            if tag == "section" and attrs.get("id"):
                self.parents[attrs["id"]] = tuple(self.stack)
            self.stack.append(tag)

        def handle_endtag(self, tag):
            if tag in self.stack:
                idx = len(self.stack) - 1 - self.stack[::-1].index(tag)
                self.stack = self.stack[:idx]

    parser = Sections()
    parser.feed(html)
    assert parser.parents["thinking-articles"] == parser.parents["thinking-handbooks"]
    assert parser.parents["thinking-briefings"] == parser.parents["thinking-handbooks"]
    assert parser.parents["weekly-ai"] == parser.parents["thinking-handbooks"]
    assert parser.parents["premium-reader-library"] == parser.parents["thinking-handbooks"]
    for section in ("weekly-ai", "thinking-briefings", "premium-reader-library"):
        assert html.count(f'id="{section}"') == 1


def test_annual_handbook_landing_copy_preserves_scope_and_access(monkeypatch):
    import page_handbooks
    monkeypatch.setattr(page_handbooks, 'handbooks_available', lambda: True)
    from page_handbooks import handbooks
    html = handbooks()
    assert "annual executive research series" in html
    assert "Connecting sector research with executive decisions" in html
    assert "Industrial AI: adoption, performance and scale" in html
    assert "What justifies a second site?" not in html
    assert "reviewed through" not in html
    assert "December 2026" not in html
    assert "31 sources reviewed in 2026" in html
    assert "30 linked references reviewed in 2026" in html
    assert "39 linked sources reviewed in 2026" in html
    assert html.count(SERIES_EDITION) == len(VOLUMES)
    for _, _, _, anchor, _, _ in VOLUMES:
        assert f'app/static/handbook-{anchor}-preview.pdf' in html
        assert f'?page=readers&amp;handbook={anchor}' in html


def test_handbook_catalogue_features_manufacturing_in_two_column_grid():
    section = handbook_collection()
    assert section.count('class="handbook-copy"') == 5
    assert section.count('data-handbook-volume="01"') == 1
    assert section.index('data-handbook-volume="01"') < section.index('data-handbook-volume="02"')
    for number, *_ in VOLUMES:
        assert section.count(f'data-handbook-volume="{number}"') == 1
    assert 'grid-template-columns:repeat(2,minmax(0,1fr))' in HANDBOOK_COLLECTION_CSS
    assert 'grid-column:1 / -1;order:-1' in HANDBOOK_COLLECTION_CSS
    assert '.handbook-catalog-grid{grid-template-columns:1fr}' not in HANDBOOK_COLLECTION_CSS

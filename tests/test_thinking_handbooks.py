"""The Handbook catalogue uses real published covers and stable library anchors."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from thinking_handbooks import handbook_collection, VOLUMES
from thinking_landing import landing


def test_published_handbooks_render_and_route_to_library():
    section = handbook_collection()
    library = (ROOT / "src" / "page_handbooks.py").read_text(encoding="utf-8")
    assert section.count('id="thinking-handbooks"') == 1
    assert section.count('class="recent-card"') == len(VOLUMES) == 3
    for number, _, cover, anchor, _, _ in VOLUMES:
        assert f'Volume {number}' in section
        assert f'?page=handbooks#handbook-{anchor}' in section
        assert f'id="handbook-{anchor}"' in library
        assert (ROOT / "static" / cover.split("?")[0]).is_file()
    assert 'href="?page=handbooks"' in section
    assert 'href="?page=thinking#thinking-handbooks"' in landing()

"""Public Market Signals downloads only serve approved, abridged PDFs."""
import asyncio
from hashlib import sha256
from html import escape
from io import BytesIO
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from pypdf import PdfReader
from starlette.requests import Request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from market_preview_delivery import market_preview_download, preview_href
from market_signals_publications import (
    edition_landing_html, find_publication, member_href, service_library_html,
)

KEY = "2026-12-28"
DIGESTS = {
    "executive": "d4f04c3bce6f980efab007efe855abc79bed5ed3f52ba95644f15d5e0bfa4dcb",
    "jobseeker": "d6bd07d14415468c5c1f15ab1c22be5f3446d64fd1a45cbe4b9820bac82a8e62",
}


async def fetch(persona, edition=KEY, method="GET", headers=()):
    scope = dict(type="http", method=method, headers=list(headers),
                 path_params={"edition": edition, "perspective": persona})
    messages = []
    incoming = asyncio.Queue()
    incoming.put_nowait({"type": "http.request", "body": b"", "more_body": False})

    async def send(message):
        messages.append(message)
        if message["type"] == "http.response.body" and not message.get("more_body", False):
            incoming.put_nowait({"type": "http.disconnect"})

    response = await market_preview_download(Request(scope, incoming.get))
    await response(scope, incoming.get, send)
    return messages[0]["status"], response.headers, b"".join(m.get("body", b"") for m in messages)


class MarketPreviewTests(unittest.TestCase):
    def test_public_preview_and_verified_member_links(self):
        library = service_library_html()
        for persona in DIGESTS:
            preview = preview_href(KEY, persona)
            member = escape(member_href(find_publication(KEY), persona))
            detail = edition_landing_html(KEY, persona)
            self.assertEqual(library.count(f'href="{preview}"'), 1)
            self.assertEqual(detail.count(f'href="{preview}"'), 2)
            for page in [library, detail]:
                self.assertIn(f'href="{member}" target="_self"', page)
                self.assertIn(f'href="{preview}" target="_blank" rel="noopener"', page)
                self.assertIn("verified Advisory account", page)
                self.assertNotIn("data:application/pdf", page)
            self.assertNotIn(preview, edition_landing_html("2026-11-21", persona))

    @patch('advisory_analytics.record_activity')
    def test_anonymous_download_and_pdf_destinations(self, record):
        for persona, digest in DIGESTS.items():
            status, headers, data = asyncio.run(fetch(persona))
            record.assert_called_once_with("preview", "market-" + persona)
            record.reset_mock()
            self.assertEqual(status, 200)
            self.assertEqual(headers["content-type"], "application/pdf")
            self.assertIn("attachment", headers["content-disposition"])
            self.assertEqual(sha256(data).hexdigest(), digest)
            doc = PdfReader(BytesIO(data))
            self.assertEqual(len(doc.pages), 6)
            self.assertIn(persona.title()+" Edition", doc.pages[0].extract_text())
            self.assertIn("Jair Ribeiro", doc.pages[1].extract_text())
            self.assertIn("Get your full edition now", doc.pages[-1].extract_text())
            links = [a.get_object()["/A"]["/URI"] for a in doc.pages[-1]["/Annots"]]
            self.assertIn("https://go.jairribeiro.com/" + member_href(find_publication(KEY), persona), links)
            status, _, body = asyncio.run(fetch(persona, method="HEAD"))
            self.assertEqual(status, 200)
            self.assertEqual(body, b"")
            record.assert_not_called()
            status, _, body = asyncio.run(fetch(persona, headers=[(b"range", b"bytes=0-4")]))
            self.assertEqual((status, body), (206, b"%PDF-"))
            record.reset_mock()

    def test_unlisted_pdfs_are_unavailable(self):
        for edition, persona in [(KEY, "full"), (KEY, "../executive"), ("2026-12-18", "executive"),
                                 ("2026-11-21", "jobseeker"), ("../", "executive")]:
            self.assertFalse(preview_href(edition, persona))
            self.assertEqual(asyncio.run(fetch(persona, edition))[0], 404)

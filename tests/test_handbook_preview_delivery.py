"""Preview routing records successful delivery, not merely a link click."""
import asyncio
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from starlette.requests import Request

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import handbook_preview_delivery as preview


class PreviewDeliveryTests(unittest.TestCase):
    def test_all_volume_links_and_legacy_alias(self):
        for slug in preview.PREVIEW_SLUGS:
            self.assertEqual(
                preview.preview_href(slug),
                f"https://jairribeiro-ai.streamlit.app/~/+/handbooks/preview/{slug}.pdf?v={preview.PREVIEW_EDITION}",
            )
            self.assertEqual(preview.legacy_preview_slug(f"/app/static/handbook-{slug}-preview.pdf"), slug)
            self.assertEqual(preview.legacy_preview_slug(f"/~/+/app/static/handbook-{slug}-preview.pdf"), slug)
        with self.assertRaises(ValueError):
            preview.preview_href("../invalid")
        self.assertIsNone(preview.legacy_preview_slug("/app/static/password.pdf"))
        self.assertIsNone(preview.legacy_preview_slug("/app/static/handbook-invalid-preview.pdf"))
        self.assertIsNone(preview.legacy_preview_slug("/app/static/handbook-finance.pdf"))

    def test_actual_response_and_head(self):
        async def perform(slug, method, headers=()):
            scope={"type":"http","method":method,"path":f"/handbooks/preview/{slug}.pdf",
                   "path_params":{"slug":slug},"headers":list(headers),"extensions":{}}
            response=await preview.handbook_preview_download(Request(scope))
            messages=[]
            async def send(message): messages.append(message)
            async def receive(): return {"type":"http.request","body":b"","more_body":False}
            await response(scope,receive,send)
            return messages
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)
            (path/"handbook-finance-preview.pdf").write_bytes(b"%PDF-test")
            with patch.object(preview,"STATIC",path), patch.object(preview,"record_preview_delivery") as record:
                got=asyncio.run(perform("finance","GET"))
                self.assertEqual(got[0]["status"],200)
                headers = dict(got[0]["headers"])
                self.assertIn(b"attachment", headers[b"content-disposition"])
                self.assertIn(f"handbook-finance-preview-{preview.PREVIEW_EDITION}.pdf".encode(),
                              headers[b"content-disposition"])
                self.assertEqual(headers[b"cache-control"], b"no-store")
                self.assertEqual(headers[b"content-type"], b"application/pdf")
                self.assertEqual(b"".join(m.get("body", b"") for m in got[1:]),b"%PDF-test")
                record.assert_called_once_with("finance")
                record.reset_mock()
                asyncio.run(perform("finance","HEAD"))
                asyncio.run(perform("finance","GET",[(b"purpose", b"prefetch")]))
                asyncio.run(perform("finance","GET",[(b"range", b"bytes=2-")]))
                self.assertEqual(asyncio.run(perform("retail","GET"))[0]["status"],404)
                self.assertEqual(asyncio.run(perform("invalid","GET"))[0]["status"],404)
                record.assert_not_called()


if __name__=="__main__":
    unittest.main()

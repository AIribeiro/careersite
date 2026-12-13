"""Regression coverage for permanent membership and direct asset routes."""
from __future__ import annotations

import base64
import hashlib
import sys
import time
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from starlette.requests import Request
from methodology_reader_access import (
    ACCESS_COOKIE, EXPIRY_COOKIE, REFRESH_COOKIE, READER_URL,
    load_resource, registered_resource,
)


def request(cookie=""):
    headers = [(b"cookie", cookie.encode())] if cookie else []
    return Request({"type":"http","method":"GET","path":"/methodology/work-value-loop/workbench",
                    "scheme":"https","server":("jairribeiro.com",443),
                    "headers":headers,"query_string":b""})


def session_cookie():
    return f"{ACCESS_COOKIE}=test; {REFRESH_COOKIE}=test-refresh; {EXPIRY_COOKIE}={int(time.time())+600}"


class MethodologyReaderTests(unittest.IsolatedAsyncioTestCase):
    async def test_no_session_no_private_payload(self):
        with patch("methodology_reader_access.load_resource") as load:
            response = await registered_resource(request(), "workbench")
            self.assertEqual(response.status_code, 303)
            self.assertEqual(response.headers["location"], READER_URL)
            self.assertIn("no-store", response.headers["cache-control"])
            load.assert_not_called()

    async def test_inactive_session_fails_closed(self):
        with patch("methodology_reader_access._verified_member", side_effect=RuntimeError("inactive")), patch("methodology_reader_access.load_resource") as load:
            response = await registered_resource(request(session_cookie()), "guide")
            self.assertEqual(response.status_code, 303)
            load.assert_not_called()

    async def test_member_download_requires_integrity_and_is_not_cached(self):
        payload=b"%PDF-1.4 test fixture"
        row={"filename":"decision-map.pdf","media_type":"application/pdf","content_b64":base64.b64encode(payload).decode(),"sha256":hashlib.sha256(payload).hexdigest()}
        with patch("methodology_reader_access._verified_member", return_value={"id":"test"}), patch("methodology_reader_access._request_json", return_value=[row]):
            response = await registered_resource(request(session_cookie()), "decision-map.pdf")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.body, payload)
            self.assertIn("attachment", response.headers["content-disposition"])
            self.assertIn("no-store", response.headers["cache-control"])

    async def test_verified_identity_without_rls_row_denied(self):
        with patch("methodology_reader_access._verified_member", return_value={"id":"test"}), patch("methodology_reader_access._request_json", return_value=[]):
            response = await registered_resource(request(session_cookie()), "example")
            self.assertEqual(response.status_code, 303)

    async def test_corrupt_content_never_served(self):
        row={"filename":"synthetic-property-maintenance-example.html","media_type":"text/html","content_b64":base64.b64encode(b"<!doctype html>test").decode(),"sha256":"0"*64}
        with patch("methodology_reader_access._verified_member", return_value={"id":"test"}), patch("methodology_reader_access._request_json", return_value=[row]):
            response = await registered_resource(request(session_cookie()), "example")
            self.assertEqual(response.status_code, 303)

    async def test_old_guide_routes_use_canonical_handbook(self):
        with patch("methodology_reader_access._verified_member", return_value={"id":"test"}), patch("methodology_reader_access.load_resource") as archived, patch("work_value_handbook_images.illustrated_pdf", return_value=b"%PDF-1.4 current handbook"):
            response = await registered_resource(request(session_cookie()), "guide.html")
            self.assertEqual(response.status_code, 303)
            self.assertEqual(response.headers["location"], "/?page=work-value-demo&view=guide")
            response = await registered_resource(request(session_cookie()), "methodology-guide.pdf")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.body, b"%PDF-1.4 current handbook")
            self.assertIn("attachment", response.headers["content-disposition"])
            self.assertIn("no-store", response.headers["cache-control"])
            archived.assert_not_called()

    def test_postgresql_wrapped_base64_example_loads(self):
        payload = b"<!doctype html><html>" + b"synthetic exercise " * 200 + b"</html>"
        row = {"filename":"synthetic-property-maintenance-example.html","media_type":"text/html",
               "content_b64":base64.encodebytes(payload).decode("ascii"),
               "sha256":hashlib.sha256(payload).hexdigest()}
        self.assertIn("\n", row["content_b64"])
        with patch("methodology_reader_access._request_json", return_value=[row]):
            self.assertEqual(load_resource("member-token", "example"), payload)
            row["content_b64"] = row["content_b64"].replace("\n", "\r\n")
            self.assertEqual(load_resource("member-token", "example"), payload)
            row["content_b64"] += "!"
            with self.assertRaises(ValueError):
                load_resource("member-token", "example")

    def test_normalization_does_not_bypass_integrity(self):
        payload = b"<!doctype html>synthetic example"
        row = {"filename":"synthetic-property-maintenance-example.html","media_type":"text/html",
               "content_b64":base64.encodebytes(payload).decode("ascii"),"sha256":"0"*64}
        with patch("methodology_reader_access._request_json", return_value=[row]):
            with self.assertRaisesRegex(ValueError, "integrity"):
                load_resource("member-token", "example")

    async def test_unknown_resource_does_not_query_backend(self):
        with patch("methodology_reader_access._request_json") as query:
            response = await registered_resource(request(session_cookie()), "../secret")
            self.assertEqual(response.status_code, 404)
            query.assert_not_called()

    async def test_first_party_executive_guide_and_legacy_attribution(self):
        from app import _work_value_loop
        from urllib.parse import parse_qs, urlsplit
        from starlette.applications import Starlette
        from starlette.routing import Route
        public = Starlette(routes=[
            Route("/methodology/work-value-loop", _work_value_loop, methods=["GET","HEAD"]),
            Route("/methodology/work-value-loop/{resource}", _work_value_loop, methods=["GET","HEAD"]),
        ])

        async def call(path, query="", method="GET"):
            # Exercise the actual ASGI route without optional TestClient dependencies.
            messages=[]
            scope={"type":"http","asgi":{"version":"3.0","spec_version":"2.4"},
                   "http_version":"1.1","method":method,"scheme":"https",
                   "path":path,"raw_path":path.encode(),"root_path":"",
                   "server":("jairribeiro.com",443),"client":("127.0.0.1",12345),
                   "headers":[],"query_string":query.encode(),"extensions":{}}
            async def receive():
                return {"type":"http.request","body":b"","more_body":False}
            async def send(message):
                messages.append(message)
            await public(scope,receive,send)
            head=next(m for m in messages if m["type"]=="http.response.start")
            headers={k.decode().lower():v.decode() for k,v in head["headers"]}
            body=b"".join(m.get("body",b"") for m in messages if m["type"]=="http.response.body")
            return head["status"],headers,body

        base="/methodology/work-value-loop"
        with patch("methodology_reader_access.load_resource") as protected:
            status,headers,body=await call(base+"/executive-guide.pdf")
            self.assertEqual(status,200)
            self.assertEqual(headers["content-type"],"application/pdf")
            self.assertIn("attachment",headers["content-disposition"])
            self.assertEqual(hashlib.sha256(body).hexdigest(),"58409c7b5d6ce9291d96e4af7b691573cf3c9113f2d3da38d79e23f6a26a0fc0")
            status,_,body=await call(base+"/executive-guide.pdf",method="HEAD")
            self.assertEqual(status,200)
            self.assertEqual(body,b"")
            protected.assert_not_called()
        for suffix,page in (("","work-value-loop"),("/demo","work-value-demo")):
            status,headers,_=await call(base+suffix,"source=pdf&utm_campaign=studio&token_hash=not-a-real-secret")
            self.assertEqual(status,307)
            self.assertEqual(parse_qs(urlsplit(headers["location"]).query),{"page":[page],"source":["pdf"],"utm_campaign":["studio"]})
        status,_,_=await call(base+"/workbench")
        self.assertEqual(status,303)

    def test_public_branch_contains_only_overview_demo_and_preview(self):
        static = ROOT / "static" / "work-value-loop"
        for filename in ("workbench.html","guide.html","methodology-guide.pdf","decision-map.pdf"):
            self.assertFalse((static / filename).exists(), filename)
        for filename in ("index.html","demo.html","decision-map.html","executive-guide.pdf"):
            self.assertTrue((static / filename).is_file(), filename)

if __name__=="__main__":
    unittest.main()

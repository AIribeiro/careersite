"""Public previews, reader-only full PDFs and download integrity."""
import asyncio
import base64
import hashlib
from pathlib import Path
import sys
import time
from types import SimpleNamespace
from unittest.mock import patch
from datetime import datetime, timedelta, timezone
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import handbook_reader_access as access
from page_handbooks import download, handbooks
from handbook_preview_delivery import preview_href
from thinking_handbooks import handbook_collection
import handbook_release as release
import page_handbooks as landing
import thinking_handbooks as thinking

@pytest.fixture
def released(monkeypatch):
    for module in (access, landing, thinking):
        monkeypatch.setattr(module, "handbooks_available", lambda: True)


def test_preview_and_register_ctas(released):
    for slug, (_, filename, _) in access.HANDBOOKS.items():
        html = download(slug, filename)
        assert f'href="{preview_href(slug)}"' in html
        assert '?page=readers&amp;handbook=' + slug in html
        assert filename not in html
        assert (ROOT / 'static' / f'handbook-{slug}-preview.pdf').is_file()
        assert not (ROOT / 'static' / filename).exists()
    assert 'create a free reader account to download the complete series' in handbook_collection()
    assert 'confirm your email to download all five volumes' in handbooks()
    assert 'Download free preview' in handbooks()
    assert 'Get the full handbook' in handbooks()

def test_full_payload_requires_token_and_valid_integrity(released):
    payload = b"%PDF-1.4 test"
    row = {"filename": access.HANDBOOKS["finance"][1],
           "media_type": "application/pdf",
           "content_b64": base64.b64encode(payload).decode(),
           "sha256": hashlib.sha256(payload).hexdigest()}
    with patch.object(access, "_request_json", return_value=[row]) as request:
        assert access.load_full_handbook("", "finance") is None
        assert access.load_full_handbook("token", "bogus") is None
        request.assert_not_called()
        assert access.load_full_handbook("token", "finance") == payload
        assert request.call_args.kwargs["token"] == "token"
    with patch.object(access, "_request_json", return_value=[]):
        assert access.load_full_handbook("unregistered", "finance") is None
    with patch.object(access, "_request_json", return_value=[dict(row, sha256="bad")]):
        try:
            access.load_full_handbook("token", "finance")
        except ValueError:
            pass
        else:
            raise AssertionError("Corrupt full handbook accepted")

def test_actual_download_endpoint_checks_membership_and_disables_cache(released):
    import site_member_http_auth as auth
    guest = SimpleNamespace(path_params={"slug": "finance"}, cookies={}, method="GET")
    with patch.object(access, "load_full_handbook") as loader:
        response = asyncio.run(access.handbook_download(guest))
        assert response.status_code == 303
        assert "handbook=finance" in response.headers["Location"]
        assert "no-store" in response.headers["Cache-Control"]
        loader.assert_not_called()
    request = SimpleNamespace(path_params={"slug": "finance"},
        cookies={auth.ACCESS_COOKIE: "test", auth.EXPIRY_COOKIE: str(int(time.time()) + 3600)}, method="GET")
    with patch.object(auth, "_verified_member", side_effect=RuntimeError("inactive")), patch.object(access, "load_full_handbook") as loader:
        response = asyncio.run(access.handbook_download(request))
        assert response.status_code == 303
        loader.assert_not_called()
    with patch.object(auth, "_verified_member", return_value={"id": "test"}), patch.object(access, "load_full_handbook", return_value=b"%PDF-test"), patch.object(access, "record_handbook_download") as log:
        response = asyncio.run(access.handbook_download(request))
        assert response.status_code == 200 and response.body == b"%PDF-test"
        assert response.headers["content-type"] == "application/pdf"
        assert "no-store" in response.headers["cache-control"]
        log.assert_called_once()

def test_handbook_email_callback_preserves_selected_volume():
    from urllib.parse import parse_qs, urlsplit
    import page_reader_native as reader
    for slug in access.HANDBOOKS:
        for returning in (False, True):
            with patch.object(reader.st, "query_params", {"page": "readers", "handbook": slug}), \
                 patch.object(reader.st, "session_state", {}), \
                 patch.object(reader, "_request_json") as request:
                reader._request_email("Reader", "reader@example.test", False, returning)
                redirect = parse_qs(urlsplit(request.call_args.args[1]).query)["redirect_to"][0]
                assert parse_qs(urlsplit(redirect).query) == {"page": ["readers"], "handbook": [slug]}
    with patch.object(reader.st, "query_params", {"page": "readers", "handbook": "invalid"}), \
         patch.object(reader.st, "session_state", {}), \
         patch.object(reader, "_request_json") as request:
        reader._request_email("Reader", "reader@example.test", False, False)
        redirect = parse_qs(urlsplit(request.call_args.args[1]).query)["redirect_to"][0]
        assert parse_qs(urlsplit(redirect).query) == {"page": ["readers"]}

def test_exact_release_boundary():
    instant = datetime(2026, 12, 22, 7, 0, tzinfo=timezone.utc)
    assert release.RELEASE_AT == instant
    assert not release.handbooks_available(instant - timedelta(microseconds=1))
    assert release.handbooks_available(instant)
    assert release.handbooks_available(instant + timedelta(seconds=1))


def test_prelaunch_all_previews_and_disabled_full_ctas(monkeypatch):
    for module in (landing, thinking):
        monkeypatch.setattr(module, "handbooks_available", lambda: False)
    for slug, (_, filename, _) in access.HANDBOOKS.items():
        html = download(slug, filename)
        assert f'href="{preview_href(slug)}"' in html
        assert 'Available 22 December · 08:00 CET' in html
        assert 'aria-disabled="true"' in html
        assert '?page=readers&amp;handbook=' not in html
        assert 'Get the full handbook' not in html
    assert '22 December at 08:00 CET' in handbooks()
    assert '22 December at 08:00 CET' in handbook_collection()


def test_prelaunch_blocks_full_resource_for_every_volume(monkeypatch):
    import site_member_http_auth as auth
    monkeypatch.setattr(access, "handbooks_available", lambda: False)
    for slug in access.HANDBOOKS:
        with patch.object(access, "_request_json") as upstream:
            assert access.load_full_handbook("verified-token", slug) is None
            upstream.assert_not_called()
        for method in ("GET", "HEAD"):
            request = SimpleNamespace(path_params={"slug": slug}, method=method,
                cookies={auth.ACCESS_COOKIE: "test", auth.EXPIRY_COOKIE: str(int(time.time()) + 3600)})
            with patch.object(auth, "_verified_member") as verify, patch.object(access, "load_full_handbook") as loader:
                response = asyncio.run(access.handbook_download(request))
                assert response.status_code == 303
                assert "handbook=" + slug in response.headers["Location"]
                assert "no-store" in response.headers["Cache-Control"]
                verify.assert_not_called()
                loader.assert_not_called()

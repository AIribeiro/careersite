import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from market_december_2026 import SLUG, VERSION, PDF_SHA, load_pair, validate_pair


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.snap=dict(archive_kind="published_edition", edition_slug=SLUG,
                       observations=[dict(code=str(i)) for i in range(53)],
                       interpretations=[dict(slug=str(i)) for i in range(5)])
        self.data=dict(edition_slug=SLUG,version=VERSION,issue_date="2026-12-27",
                       source_register=[dict(id=f"S{i:02}") for i in range(1,10)],
                       evidence_codes=[str(i) for i in range(53)], brief_slugs=[str(i) for i in range(5)],
                       readers={key:dict(pdf="YWJj",pages=13,sections=[],sha256=v) for key,v in PDF_SHA.items()})

    def test_no_session(self):
        with self.assertRaises(PermissionError):
            load_pair("",self.snap)

    def test_edition_bound(self):
        for changed in [dict(edition_slug="wrong"),dict(archive_kind="retrospective_title_basket"),
                        dict(observations=[]),dict(interpretations=[])]:
            with self.assertRaises(ValueError):
                validate_pair(self.data,{**self.snap,**changed})

    def test_missing_or_corrupted_files(self):
        with self.assertRaises(ValueError):
            validate_pair(self.data,self.snap)
        del self.data["readers"]["jobseeker"]
        with self.assertRaises(ValueError):
            validate_pair(self.data,self.snap)

    def test_incomplete_or_unpublished_pair(self):
        with patch("site_cms._rest_url",side_effect=lambda u:u),patch("site_cms._request_json",return_value=[]) as get:
            with self.assertRaises(ValueError):
                load_pair("fixture",self.snap)
            self.assertIn("is_published=eq.true",get.call_args.args[1])
            self.assertIn(SLUG,get.call_args.args[1])
            self.assertEqual(get.call_args.kwargs["token"],"fixture")

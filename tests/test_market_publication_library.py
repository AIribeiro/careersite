"""Independent Market Signals edition landing pages and release history contracts."""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
import json
import re
import sys
import unittest
from unittest.mock import patch
from PIL import Image
from urllib.parse import parse_qs

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))

from market_signals_publications import (
    CATALOG_PATH, LIBRARY_CSS, edition_href, edition_landing_html,
    find_publication, member_href, publication_catalogue, service_library_html,
)
from page_advisory_market_signals import advisory_market_signals


class _Parser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]; self.images=[]; self.ids=[]; self.text=[]
    def handle_starttag(self,tag,attrs):
        info=dict(attrs)
        if tag=="a": self.links.append(info)
        if tag=="img": self.images.append(info)
        if info.get("id"):self.ids.append(info["id"])
    def handle_data(self,data):
        self.text.append(data)


class MarketSignalsPublicationLibraryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.library=service_library_html()
        cls.page=advisory_market_signals()
        cls.catalogue=publication_catalogue()

    def test_public_archive_only_contains_verified_published_records(self):
        manifest=json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        self.assertEqual(len(self.catalogue),4)
        self.assertEqual([x["published_on"] for x in self.catalogue],
                         ["2026-12-28","2026-11-21","2026-11-17","2026-11-16"])
        self.assertEqual([e["status"] for e in self.catalogue],["published"]*4)
        self.assertEqual(len(manifest["revisions"]),2)
        self.assertTrue(all(x["status"]=="withdrawn" for x in manifest["revisions"]))
        self.assertIn("2026-12-28", self.library)
        self.assertNotIn("No December issue, PDF or reader edition is published yet",self.library)
        self.assertEqual(self.catalogue[0]["edition_slug"],"sweden-ai-data-market-review-2026-12")
        self.assertIn("Initial executive-only research record",self.library)

    def test_service_home_is_evergreen_and_not_the_old_november_overview(self):
        self.assertIn('id="market-research-library-title"',self.library)
        self.assertIn("Swedish AI &amp; Data Market Review",self.library)
        self.assertIn("New edition · December 2026",self.library)
        self.assertIn('id="msl-current-title">December 2026 edition', self.library)
        self.assertIn("PUBLICATION ARCHIVE",self.library)
        self.assertIn("Previous editions",self.library)
        self.assertNotIn('id="ms-video"',self.library)
        self.assertIn("id=\"msl-archive\"",self.library)
        self.assertIn("msl-section",self.library)
        self.assertIn("MARKET_SIGNALS_LANDING_CSS", (ROOT/"src/page_advisory_market_signals.py").read_text(encoding="utf-8"))
        self.assertIn(".site.ms-library .msl-hero {background:", self.page)
        self.assertIn("id=\"msl-current\"",self.page)
        self.assertEqual(self.page.count('<footer class="footer portfolio-utility-footer"'),1)

    def test_all_releases_show_their_own_pages_in_date_order(self):
        current, previous = self.library.split('id="msl-archive"')
        self.assertNotIn("2026-12-28", previous)
        self.assertNotIn("2026-11-21", current)
        self.assertIn('datetime="2026-11-18">18 November 2026', previous)
        self.assertNotIn("2026-11-16/jobseeker", previous)
        self.assertEqual(previous.count('class="msl-release"'), 3)
        self.assertLess(previous.index("2026-11-21"), previous.index("2026-11-17"))
        self.assertLess(previous.index("2026-11-17"), previous.index("2026-11-16"))
        parser = _Parser()
        parser.feed(self.library)
        sources = {i["src"] for i in parser.images}
        self.assertEqual(len(sources), 21)
        for release in self.catalogue:
            for persona in release["perspectives"]:
                key = release["key"]
                self.assertIn(edition_href(key, persona), [a["href"] for a in parser.links])
                detail = _Parser()
                detail.feed(edition_landing_html(key, persona))
                self.assertTrue(all(i["src"] in sources for i in detail.images))

    def test_newest_published_month_promotes_both_readers_and_moves_prior_release(self):
        newer = dict(self.catalogue[0], key="2027-02-01", published_on="2027-02-01",
                     issue_label="January 2027 · Winter review", title="Next review")
        with patch("market_signals_publications.publication_catalogue", return_value=(newer, *self.catalogue)):
            current, previous = service_library_html().split('id="msl-archive"')
        self.assertIn("New edition · January 2027", current)
        self.assertIn("1 February 2027", current)
        for persona in ("executive", "jobseeker"):
            self.assertIn(f"2027-02-01/{persona}-1.webp", current)
            self.assertIn(f"2026-12-28/{persona}-1.webp", previous)

    def test_seven_genuine_unique_reader_routes_and_safe_member_links(self):
        expected={("2026-12-28","executive"),("2026-12-28","jobseeker"),("2026-11-21","executive"),("2026-11-21","jobseeker"),
                  ("2026-11-17","executive"),("2026-11-17","jobseeker"),
                  ("2026-11-16","executive")}
        found={(entry["key"],kind) for entry in self.catalogue
               for kind in entry["perspectives"]}
        self.assertEqual(found,expected)
        for key,persona in expected:
            with self.subTest(key=key,persona=persona):
                entry=find_publication(key)
                page=edition_landing_html(key,persona)
                parser=_Parser();parser.feed(page)
                self.assertEqual(len(parser.ids),len(set(parser.ids)))
                self.assertIn(entry["perspectives"][persona]["title"]," ".join(parser.text))
                self.assertIn(entry["published_on"],page)
                self.assertIn(entry["edition_slug"],member_href(entry,persona))
                self.assertEqual(page.count('id="msl-edition-contents"'),1)
                self.assertEqual(page.count('class="msl-focus"'),len(entry["perspectives"][persona]["focus"]))
                self.assertEqual(len(parser.images), 3)
                self.assertNotIn("application/pdf", page)
                self.assertIn("Inside the "+entry["issue_label"].split(" · ")[0]+" "+persona.title()+" Edition", page)
                reader = entry["perspectives"][persona]
                samples = reader.get("preview_files") or reader["sample_pages"]
                numbers = [1] + sorted(x["page"] for x in samples)
                for img, number in zip(parser.images, numbers):
                    src = f"app/static/market-signals/gallery/{key}/{persona}-{number}.webp"
                    self.assertEqual(img["src"], src)
                    self.assertIn(persona.title()+" Edition", img["alt"])
                    self.assertIn(src, [a["href"] for a in parser.links])
                    with Image.open(ROOT / src.removeprefix("app/")) as picture:
                        picture.load()
                        self.assertEqual(picture.format, "WEBP")
                        self.assertGreaterEqual(picture.width, 1060)
                        self.assertGreater(picture.height, picture.width)
                self.assertIn("Read the research in its original context",page)
                member_urls=[x["href"] for x in parser.links if "advisory-access" in x.get("href","")]
                self.assertTrue(member_urls)
                for url in member_urls:
                    params=parse_qs(url[1:])
                    self.assertEqual(params["page"],["advisory-access"])
                    self.assertEqual(params["view"],["market-signals"])
                    self.assertEqual(params["edition"],[entry["edition_slug"]])
                    self.assertEqual(params["perspective"],[persona])
        self.assertNotEqual(
            edition_landing_html("2026-11-21","executive"),
            edition_landing_html("2026-11-21","jobseeker")
        )

    def test_original_jobseeker_edition_has_its_real_18_november_issue_date(self):
        original=find_publication("2026-11-17")
        self.assertEqual(original["published_on"],"2026-11-17")
        self.assertEqual(original["perspectives"]["jobseeker"]["published_on"],"2026-11-18")
        self.assertEqual(original["jobseeker_version"],"1.1")
        job=edition_landing_html("2026-11-17","jobseeker")
        executive=edition_landing_html("2026-11-17","executive")
        self.assertIn("Jobseeker Edition 1.1 issued 2026-11-18",job)
        self.assertIn("Executive Edition 2.0.2 issued 2026-11-17",executive)
        self.assertIn("edition=2026-11-17",edition_href("2026-11-17","jobseeker"))
        metadata=(ROOT/"src/site_meta.py").read_text(encoding="utf-8")
        self.assertIn('"datePublished":issue_date',metadata)

    def test_unknown_draft_or_nonexistent_perspective_fails_closed(self):
        for key,persona in [
            ("2026-12-18","executive"),
            ("2026-11-16","jobseeker"),
            ("../admin","executive"),
            ("2026-11-21","publisher"),
        ]:
            page=advisory_market_signals(edition=key,perspective=persona)
            self.assertIn("This edition is not published",page)
            self.assertNotIn("market_signals_edition_access_",page)
            self.assertNotIn("Download complete",page)
            self.assertIn("Browse published research",page)

    def test_original_november_overview_is_retained_and_separately_linkable(self):
        old=advisory_market_signals(edition="2026-11-21",perspective="overview")
        self.assertIn('id="ms-video"',old)
        self.assertIn("17–18 November editions remain archived",old)
        self.assertIn("Jobseeker Edition 1.2",old)
        self.assertIn("Two editions. One evidence base.",old)
        self.assertNotIn('id="msl-archive"',old)

    def test_member_archive_selection_is_exact_slug_and_uses_existing_rls(self):
        src=(ROOT/"src/page_advisory_market_signals.py").read_text(encoding="utf-8")
        self.assertIn('str(st.query_params.get("edition") or "").strip()',src)
        self.assertIn('item.get("archive_kind") == "published_edition"',src)
        self.assertIn('requested_archive is not None',src)
        self.assertIn('requested_edition != st.session_state.get("market_signals_last_linked_edition")',src)
        self.assertIn('from market_archive import',src)
        self.assertIn('load_market_archives(token)',src)
        self.assertNotIn("auth.users",src)

    def test_public_edition_continuation_and_accessibility(self):
        for key,persona in [
            ("2026-12-28","executive"),("2026-12-28","jobseeker"),
            ("2026-11-21","executive"),("2026-11-21","jobseeker"),
            ("2026-11-17","executive"),("2026-11-17","jobseeker"),
            ("2026-11-16","executive"),
        ]:
            full=advisory_market_signals(edition=key,perspective=persona)
            parser=_Parser();parser.feed(full)
            self.assertEqual(full.count('<footer class="footer portfolio-utility-footer"'),1)
            self.assertIn('id="advisory-market-signals-continue"',full)
            self.assertIn('id="msl-detail-title"',full)
            self.assertTrue(all(x.get("alt") for x in parser.images))
            self.assertIn("Browse other releases",full)
        self.assertIn(".site.ms-library .msl-grid {grid-template-columns:minmax(0,1fr)",LIBRARY_CSS)
        self.assertIn(":focus-visible",LIBRARY_CSS)

    def test_future_release_policy_and_draft_never_publicly_advertised_as_live(self):
        policy=json.loads((ROOT/"docs/market_signals/DECEMBER_2026_DRAFT_MANIFEST.json").read_text(encoding="utf-8"))
        self.assertFalse(policy["publish"])
        self.assertEqual(policy["status"],"draft_internal_hold")
        self.assertEqual(set(policy["editions"]),{"executive","jobseeker"})
        for entry in self.catalogue:
            self.assertNotIn("draft",entry["edition_slug"])
            self.assertNotEqual(entry["edition_slug"],policy["edition_slug"])
        self.assertEqual(len(list((ROOT/"static/market-signals/previews").glob("unionen-2026-11/*.png"))),4)

if __name__=="__main__":
    unittest.main()

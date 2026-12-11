"""Regression coverage for the shared newsletter footer."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from editorial_newsletter_footer import append_newsletter_footer, newsletter_footer


class EditorialNewsletterFooterTests(unittest.TestCase):
    def test_exact_approved_copy_and_destination(self):
        html = newsletter_footer()
        self.assertIn("AI moves fast. Good decisions need perspective.", html)
        self.assertIn("Subscribe to my newsletter for independent perspectives on AI, data and enterprise leadership, including exclusive editorial insights and practical resources for better business decisions.", html)
        self.assertIn('href="https://jairribeiro.com/?page=newsletter"', html)
        self.assertIn("Subscribe to the newsletter →", html)
        self.assertIn("Free subscription. Unsubscribe at any time.", html)

    def test_full_reader_footer_before_sharing(self):
        raw = '<main><article><p>Original text</p><section class="article-share">Share</section></article></main>'
        html = append_newsletter_footer(raw)
        self.assertLess(html.index("Original text"), html.index('aria-label="Newsletter invitation"'))
        self.assertLess(html.index('aria-label="Newsletter invitation"'), html.index('<section class="article-share">'))
        self.assertEqual(html.count('aria-label="Newsletter invitation"'), 1)
        self.assertEqual(append_newsletter_footer(html), html)

    def test_public_preview_without_share_footer(self):
        raw = "<main><article>Preview</article></main><footer>Navigation</footer>"
        html = append_newsletter_footer(raw)
        self.assertIn('class="editorial-newsletter-footer newsletter-footer-standalone"', html)
        self.assertLess(html.index('aria-label="Newsletter invitation"'), html.index("</main>"))
        self.assertEqual(append_newsletter_footer(html), html)

    def test_no_publication_markup_is_unchanged(self):
        self.assertEqual(append_newsletter_footer("<p>Not a publication</p>"), "<p>Not a publication</p>")

    def test_cms_renderer_covers_formats_and_lifecycle(self):
        from site_cms import CmsArticle, render_cms_article
        for kind in ("Article", "Executive Briefing", "Weekly AI"):
            for status in ("published", "draft"):
                with self.subTest(kind=kind, status=status):
                    article = CmsArticle(kind=kind, status=status, content_html="<p>Source</p>")
                    with patch("site_cms._render_cms_article", return_value="<main>Publication</main>") as reader:
                        html = render_cms_article(article)
                    reader.assert_called_once_with(article)
                    self.assertEqual(html.count('aria-label="Newsletter invitation"'), 1)
                    self.assertEqual(article.content_html, "<p>Source</p>")

    def test_legacy_and_editor_preview_integration(self):
        for relative in ("src/page_thinking.py", "src/page_admin.py"):
            code = (ROOT / relative).read_text(encoding="utf-8")
            self.assertIn("append_newsletter_footer(", code)


if __name__ == "__main__":
    unittest.main()

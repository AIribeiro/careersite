"""Shared publication-template newsletter invitation.

Keep this outside CMS article bodies so existing and future publications
inherit identical editorial copy without modifying source material.
"""

NEWSLETTER_URL = "https://jairribeiro.com/?page=newsletter"
_MARKER = 'data-analytics-section="editorial-newsletter-footer"'

_CSS = """<style>
.editorial-newsletter-footer {
    box-sizing: border-box;
    margin: 30px 0;
    padding: clamp(20px, 3.5vw, 32px);
    border: 1px solid #dcd5c9;
    border-left: 3px solid #a76b43;
    border-radius: 6px;
    background: #f8f6f1;
    color: #172a3d;
    text-align: left;
}
.editorial-newsletter-footer.newsletter-footer-standalone {
    width: min(1050px, calc(100% - 32px));
    margin: 30px auto;
}
.editorial-newsletter-footer .newsletter-footer-title {
    margin: 0 0 10px;
    color: #14283b;
    font: 600 clamp(21px, 2.3vw, 28px)/1.25 Georgia, serif;
}
.editorial-newsletter-footer .newsletter-footer-copy {
    max-width: 720px;
    margin: 0 0 18px;
    color: #354454;
    font-size: 15px;
    line-height: 1.65;
}
.editorial-newsletter-footer a.newsletter-footer-cta {
    display: inline-flex;
    max-width: 100%;
    box-sizing: border-box;
    padding: 11px 18px;
    align-items: center;
    justify-content: center;
    background: #14283b;
    border-radius: 4px;
    color: #fff !important;
    font-size: 14px;
    font-weight: 600;
    line-height: 1.4;
    text-decoration: none !important;
}
.editorial-newsletter-footer a.newsletter-footer-cta:hover {
    background: #27445d;
}
.editorial-newsletter-footer a.newsletter-footer-cta:focus-visible {
    outline: 3px solid #a76b43;
    outline-offset: 3px;
}
.editorial-newsletter-footer .newsletter-footer-note {
    display: block;
    margin-top: 12px;
    color: #596575;
    font-size: 12px;
    line-height: 1.5;
}
@media (max-width: 480px) {
    .editorial-newsletter-footer { padding: 20px; margin: 24px 0; }
    .editorial-newsletter-footer.newsletter-footer-standalone {
        margin: 24px auto;
    }
    .editorial-newsletter-footer a.newsletter-footer-cta { width: 100%; }
}
</style>"""


def newsletter_footer(*, standalone: bool = False) -> str:
    classes = "editorial-newsletter-footer"
    if standalone:
        classes += " newsletter-footer-standalone"
    return _CSS + f"""
<section class="{classes}" {_MARKER} aria-label="Newsletter invitation">
    <h2 class="newsletter-footer-title">AI moves fast. Good decisions need perspective.</h2>
    <p class="newsletter-footer-copy">Subscribe to my newsletter for independent perspectives on AI, data and enterprise leadership, including exclusive editorial insights and practical resources for better business decisions.</p>
    <a class="newsletter-footer-cta" href="{NEWSLETTER_URL}" target="_self" data-hq-event="editorial_newsletter_subscribe">Subscribe to the newsletter →</a>
    <small class="newsletter-footer-note">Free subscription. Unsubscribe at any time.</small>
</section>
"""


def append_newsletter_footer(document: str) -> str:
    """Insert once, before article sharing or at the end of the reading area."""
    if _MARKER in document:
        return document
    share = document.rfind('<section class="article-share">')
    if share >= 0:
        return document[:share] + newsletter_footer() + document[share:]
    end = document.rfind("</main>")
    if end >= 0:
        return document[:end] + newsletter_footer(standalone=True) + document[end:]
    return document

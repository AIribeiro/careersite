"""Unified editorial invitation for the Reader Library and Thinking newsletter.

A static, accessible section on the Thinking landing page. Explains the
distinct reading and email subscription benefits without confusing the public
archive with registered early access or making a paid-subscription claim.
"""
from __future__ import annotations


READER_INVITATION_CSS = r"""<style>
.site .thinking-reader-invite{background:#f0ece4;padding:clamp(32px,5vw,62px) 0;border-top:1px solid #e1d9cd;border-bottom:1px solid #ddd2c5}
.site .thinking-reader-invite .container{max-width:1180px}
.site .thinking-reader-kicker{display:block;color:#aa6039;font:800 11px/1.5 Arial,sans-serif;text-transform:uppercase;letter-spacing:.15em;margin:0 0 17px}
.site .thinking-reader-intro{display:grid;grid-template-columns:minmax(0,1.24fr) minmax(250px,.76fr);align-items:start;gap:clamp(26px,5.5vw,90px)}
.site .thinking-reader-intro h2{max-width:760px;margin:0;color:#152d40;font:450 clamp(35px,4.15vw,53px)/1.12 Georgia,serif;letter-spacing:-.028em;text-wrap:balance}
.site .thinking-reader-intro>p{margin:8px 0 0;max-width:410px;color:#435565;font:400 clamp(15px,1.4vw,17px)/1.75 Arial,sans-serif}
.site .thinking-reader-benefits{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0;margin:26px 0 0;border-top:1px solid #cec4b8;border-bottom:1px solid #cec4b8}
.site .thinking-reader-benefit{box-sizing:border-box;min-width:0;display:flex;flex-direction:column;align-items:flex-start;padding:24px clamp(16px,2.7vw,31px) 24px 0}
.site .thinking-reader-benefit+.thinking-reader-benefit{border-left:1px solid #d8cbbf;padding-left:clamp(16px,2.7vw,31px)}
.site .thinking-reader-benefit span{display:block;margin-bottom:18px;color:#a35e3b;font:800 10px/1.5 Arial,sans-serif;letter-spacing:.13em;text-transform:uppercase}
.site .thinking-reader-benefit h3{font:450 clamp(23px,2.25vw,29px)/1.2 Georgia,serif;color:#152d40;margin:0 0 13px;text-wrap:balance}
.site .thinking-reader-benefit p{font:400 14px/1.72 Arial,sans-serif;color:#4a5a65;margin:0}
.site .thinking-reader-benefit .thinking-reader-cta{box-sizing:border-box;display:inline-flex;min-height:44px;align-items:center;justify-content:center;margin-top:auto;padding:12px 18px;border:1px solid #17374a;font:750 12px/1.4 Arial,sans-serif;text-decoration:none!important;text-align:center;color:#15374c!important;background:transparent}
.site .thinking-reader-benefit .thinking-reader-cta.primary{background:#15374c;color:#fff!important}
.site .thinking-reader-benefit .thinking-reader-cta:hover,.site .thinking-reader-benefit .thinking-reader-cta:focus-visible{background:#e2dacf;color:#15374c!important;outline:2px solid #a35e3b;outline-offset:3px}
.site .thinking-reader-benefit p{margin-bottom:20px}
.site .thinking-reader-steps{margin-top:18px;color:#4c5b65;font:400 13px/1.65 Arial,sans-serif}
.site .thinking-reader-steps p{margin:0}
@media(max-width:920px){.site .thinking-reader-intro{grid-template-columns:1fr;gap:13px}.site .thinking-reader-intro>p{max-width:810px}}
@media(max-width:700px){.site .thinking-reader-invite{padding:30px 0 35px}.site .thinking-reader-benefits{grid-template-columns:1fr;margin-top:22px}.site .thinking-reader-benefit{padding:22px 0!important}.site .thinking-reader-benefit+.thinking-reader-benefit{border-left:0;border-top:1px solid #d8cbbf}.site .thinking-reader-benefit .thinking-reader-cta{width:100%}}
</style>"""


def reader_invitation() -> str:
    """Visible for every visitor, independent of authentication or CMS latency."""
    return READER_INVITATION_CSS + """<section class="thinking-reader-invite" id="premium-reader-library"
        data-analytics-section="thinking-premium-reader-library" aria-labelledby="thinking-reader-heading">
      <div class="container">
        <span class="thinking-reader-kicker">Thinking · Your free Reader membership</span>
        <div class="thinking-reader-intro">
          <h2 id="thinking-reader-heading">Go beyond the headlines. Stay part of the conversation.</h2>
          <p>Explore complete publications, examine the reasoning behind enterprise AI decisions
          and choose how you want to receive new perspectives.</p>
        </div>
        <div class="thinking-reader-benefits">
          <article class="thinking-reader-benefit">
            <span>Premium Reader Library</span>
            <h3>Read deeper.</h3>
            <p>Read new Executive AI Briefings, leadership articles and Weekly AI immediately.
            Revisit saved briefings and available infographic PDFs.</p>
            <a class="thinking-reader-cta primary" href="?page=readers" target="_self"
            data-hq-event="thinking_premium_reader_access">Open the Reader Library →</a>
          </article>
          <article class="thinking-reader-benefit">
            <span>Thinking newsletter</span>
            <h3>Stay connected.</h3>
            <p>Receive new perspectives in your inbox, together with additional subscriber-only
            commentary, practical decision questions and selected resources.</p>
            <a class="thinking-reader-cta" href="?page=newsletter" target="_self"
            data-hq-event="thinking_newsletter_open">Explore the newsletter →</a>
          </article>
        </div>
        <div class="thinking-reader-steps">
          <p><strong>One free account. Two ways to engage.</strong> Articles and Weekly AI open after seven days and a newer release; briefings open after one month.
          No account is needed for open editions. Newsletter emails are optional, and you control
          your subscription. No payment details required.</p>
        </div>
      </div>
    </section>"""

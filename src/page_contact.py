from __future__ import annotations

import site_assets
from site_assets import CV_URI, EMAIL, LINKEDIN, ADVISORY_EMAIL, READERS_EMAIL
from site_components import nav, CV_DOWNLOAD_NAME
from about_next_navigation import portfolio_next_navigation


def contact() -> str:
    cv = f'<a href="?page=cv" target="_self" data-hq-event="cv_choices_contact">View CV formats →</a>' if CV_URI else ""
    contact_uri = getattr(site_assets, "CONTACT_URI", site_assets.ABOUT_BW_URI)
    # Contact-specific semantic footer: one final contact block instead of a
    # duplicate sidebar and stacked links. The three actions remain a row.
    contact_footer = f'''<footer class="footer contact-footer" aria-label="Direct contact">
      <div class="container">
        <div class="contact-footer-row">
          <div class="contact-footer-intro">
            <p class="contact-footer-eyebrow">Direct contact</p>
            <p>Email or LinkedIn is the easiest way to reach me.</p>
          </div>
          <nav class="contact-footer-links" aria-label="Contact options">
            <a href="mailto:{EMAIL}" aria-label="Email {EMAIL}" data-hq-event="email_contact">
              <span class="contact-footer-email-full">{EMAIL}</span>
              <span class="contact-footer-email-short">Email</span>
            </a>
            <a href="{LINKEDIN}" target="_blank" rel="noopener" data-hq-event="linkedin_contact">LinkedIn ↗</a>
            {cv}
          </nav>
        </div>
        <p class="contact-footer-copyright">© 2026 Jair Ribeiro · Gothenburg, Sweden · <a href="?page=privacy" target="_self" data-hq-event="contact_privacy">Privacy &amp; data</a> · <a href="?page=advisory" target="_self" data-hq-event="contact_advisory">Executive advisory</a></p>
      </div>
    </footer>'''
    return f'''{nav("contact")}<main><section class="pagehero"><div class="container"><p class="eyebrow">Contact</p><h1>Connect on AI &amp; Data leadership.</h1><p>My work connects AI and data strategy with business priorities, technical delivery, responsible adoption and practical results.</p></div></section><section class="section paper"><div class="container contactgrid contactgrid-wide"><div><p class="eyebrow">Where my experience fits</p><h2>Start with the problem, not a long list of titles.</h2><p>The work in this portfolio focuses on helping large organizations make better choices about AI and data, from deciding where to focus to making new capabilities useful in everyday work. It spans:</p><div class="focus"><div>Enterprise AI &amp; Data leadership</div><div>Enterprise AI adoption, coaching and workflow change</div><div>AI / Data operating models and Centers of Excellence</div><div>AI governance and Responsible AI</div><div>AI portfolio, value and cross-functional product delivery</div><div>Selected advisory or interim leadership work</div></div><p>Based in Gothenburg · Leadership opportunities across Sweden, including Stockholm · Hybrid, remote and travel arrangements considered.</p></div></div></section><section class="section white" id="contact-pathways" aria-labelledby="contact-pathways-title" data-analytics-section="contact-pathways">
 <div class="container"><p class="eyebrow">The right conversation</p><div class="head"><h2 id="contact-pathways-title">Choose a direct route.</h2><p>A short explanation of the context is useful. These addresses serve different purposes and reach the appropriate conversation.</p></div>
 <div class="grid3 contact-pathways-grid">
  <article class="card"><span class="org">Leadership &amp; speaking</span><h3>Direct contact</h3><p>Career mandates, leadership conversations, panels and professional invitations.</p><p><a href="mailto:{EMAIL}" data-hq-event="contact_personal_route">{EMAIL} →</a></p><p><a class="btn dark" href="?page=cv" target="_self" data-hq-event="cv_choices_contact_leadership">View &amp; download my CV →</a></p></article>
  <article class="card"><span class="org">Selective pro-bono advisory</span><h3>Business decisions</h3><p>Submit a specific AI or data leadership decision for individual review. Focused discussions are free, subject to relevance and availability.</p><p><a href="?page=advisory" target="_self" data-hq-event="contact_advisory_route">Explore executive advisory →</a></p></article>
  <article class="card"><span class="org">Free Executive AI Reader Library</span><h3>Reader assistance</h3><p>Help with free registration, complete publications and available infographic PDFs.</p><p><a href="mailto:{READERS_EMAIL}" data-hq-event="contact_reader_route">{READERS_EMAIL} →</a></p></article>
 </div></div></section><section class="section contact-closing" aria-labelledby="contact-closing-title"><div class="container contactvisual"><div class="contact-closing-copy"><p class="eyebrow contact-closing-eyebrow">A first conversation</p><h2 id="contact-closing-title">Where can AI and data make a real impact?</h2><p>The best conversations start with a business challenge: what needs to improve, what is slowing progress, and what results matter most. From there, we can focus on the priorities, people and decisions that make a difference.</p><span class="contact-closing-rule" aria-hidden="true"></span></div><div class="contact-closing-visual"><figure class="contactportrait"><img src="{contact_uri}" alt="Jair Ribeiro speaking at an industry leadership panel" loading="lazy" decoding="async"></figure></div></div></section>{portfolio_next_navigation("contact")}</main>{contact_footer}'''
